"""Ingresso na carteira digital (HU-064): Carteira do Google e Apple Wallet.

- Google: link ``https://pay.google.com/gp/v/save/<JWT>``. O JWT (RS256, assinado com a chave
  da conta de serviço) leva a classe da sessão e o objeto do ingresso; o Google cria os dois ao
  salvar. Não há chamada de rede aqui.
- Apple: arquivo ``.pkpass`` (zip com pass.json, imagens, manifest.json e a assinatura PKCS#7
  destacada do manifesto, feita com o certificado do Pass Type ID e o intermediário WWDR).

Os dois levam o MESMO QR assinado do ingresso (a portaria lê igual), nome do participante,
evento, data, abertura dos portões, local, tipo e código curto. Nunca CPF, valor ou meio de
pagamento. Sem as credenciais (Configurações › Carteira digital), ``disponivel`` devolve False
e os botões não aparecem.
"""
import base64
import hashlib
import io
import json
import zipfile
from zoneinfo import ZoneInfo

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import pkcs7
from django.conf import settings
from PIL import Image, ImageDraw

from . import agenda
from .models import Ingresso

COR_PADRAO = "#1D4ED8"
SALVAR_GOOGLE = "https://pay.google.com/gp/v/save/"


def config():
    from configuracoes.models import CarteiraDigital

    return CarteiraDigital.objects.filter(pk=1).first()


def disponivel(ingresso, cfg=None):
    """Quais botões mostrar para este ingresso: {"google": bool, "apple": bool}."""
    cfg = cfg if cfg is not None else config()
    ok = ingresso is not None and ingresso.situacao == Ingresso.Situacao.DISPONIVEL and cfg is not None
    return {"google": ok and cfg.google_pronta, "apple": ok and cfg.apple_pronta}


def _produtora():
    from configuracoes.servicos import atual

    return atual()


def _cor(produtora):
    cor = (produtora.cor_destaque if produtora else "") or COR_PADRAO
    return cor if len(cor) == 7 and cor.startswith("#") else COR_PADRAO


def _iso(dt, fuso):
    return dt.astimezone(fuso).isoformat(timespec="seconds")


def _id(texto):
    """IDs da Carteira do Google: letras, números, ponto, hífen e sublinhado."""
    return "".join(c if c.isalnum() or c in "._-" else "-" for c in texto)


# --- Google ---

def _b64url(dados):
    return base64.urlsafe_b64encode(dados).rstrip(b"=").decode()


def jwt_rs256(payload, chave_pem):
    chave = serialization.load_pem_private_key(chave_pem.encode(), password=None)
    cabecalho = _b64url(json.dumps({"alg": "RS256", "typ": "JWT"}, separators=(",", ":")).encode())
    corpo = _b64url(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode())
    assinatura = chave.sign(f"{cabecalho}.{corpo}".encode(), padding.PKCS1v15(), hashes.SHA256())
    return f"{cabecalho}.{corpo}.{_b64url(assinatura)}"


def objetos_google(ingresso, cfg):
    s, produtora = ingresso.sessao, _produtora()
    fuso = ZoneInfo(s.evento.fuso_horario)
    texto = lambda v: {"defaultValue": {"language": "pt-BR", "value": v}}  # noqa: E731
    datas = {"start": _iso(s.inicio, fuso), "end": _iso(agenda.fim(s), fuso)}
    if s.abertura_portoes:
        datas["doorsOpen"] = _iso(s.abertura_portoes, fuso)
    classe = {
        "id": _id(f"{cfg.google_emissor_id}.sessao-{s.pk}"),
        "issuerName": produtora.nome_fantasia if produtora else "Gestão de Shows",
        "eventName": texto(s.evento.nome), "reviewStatus": "UNDER_REVIEW",
        "venue": {"name": texto(s.local.nome), "address": texto(agenda.endereco(s))},
        "dateTime": datas, "hexBackgroundColor": _cor(produtora),
    }
    if produtora and produtora.logo and settings.SITE_URL.startswith("https://"):
        classe["logo"] = {"sourceUri": {"uri": f"{settings.SITE_URL}{produtora.logo.url}"}}
    objeto = {
        "id": _id(f"{cfg.google_emissor_id}.ingresso-{ingresso.codigo_curto}"), "classId": classe["id"], "state": "ACTIVE",
        "barcode": {"type": "QR_CODE", "value": ingresso.qr_token, "alternateText": ingresso.codigo_curto},
        "ticketHolderName": ingresso.participante_nome, "ticketNumber": ingresso.codigo_curto,
        "ticketType": texto(ingresso.item.tipo_entrada.nome),
    }
    return classe, objeto


def link_google(ingresso, cfg=None):
    cfg = cfg or config()
    classe, objeto = objetos_google(ingresso, cfg)
    payload = {"iss": cfg.google_conta_servico, "aud": "google", "typ": "savetowallet", "origins": [settings.SITE_URL],
               "payload": {"eventTicketClasses": [classe], "eventTicketObjects": [objeto]}}
    return SALVAR_GOOGLE + jwt_rs256(payload, cfg.google_chave_privada)


# --- Apple ---

def _rgb(cor):
    return f"rgb({int(cor[1:3], 16)}, {int(cor[3:5], 16)}, {int(cor[5:7], 16)})"


def pass_json(ingresso, cfg):
    s, produtora = ingresso.sessao, _produtora()
    fuso = ZoneInfo(s.evento.fuso_horario)
    nome_produtora = produtora.nome_fantasia if produtora else "Gestão de Shows"
    campo = lambda chave, rotulo, valor: {"key": chave, "label": rotulo, "value": valor}  # noqa: E731
    dados = {
        "formatVersion": 1, "passTypeIdentifier": cfg.apple_pass_type_id, "teamIdentifier": cfg.apple_team_id,
        "serialNumber": ingresso.codigo_curto, "organizationName": nome_produtora, "description": f"Ingresso · {s.evento.nome}",
        "logoText": nome_produtora, "backgroundColor": _rgb(_cor(produtora)), "foregroundColor": "rgb(255, 255, 255)",
        "labelColor": "rgb(255, 255, 255)", "relevantDate": _iso(s.inicio, fuso),
        "barcodes": [{"format": "PKBarcodeFormatQR", "message": ingresso.qr_token, "messageEncoding": "iso-8859-1",
                      "altText": ingresso.codigo_curto}],
        "eventTicket": {
            "primaryFields": [campo("evento", "Evento", s.evento.nome)],
            "secondaryFields": [campo("data", "Data", s.inicio.astimezone(fuso).strftime("%d/%m/%Y %H:%M")),
                                campo("portoes", "Portões",
                                      s.abertura_portoes.astimezone(fuso).strftime("%H:%M") if s.abertura_portoes else "a confirmar")],
            "auxiliaryFields": [campo("participante", "Participante", ingresso.participante_nome),
                                campo("tipo", "Tipo", ingresso.item.tipo_entrada.nome),
                                campo("codigo", "Código", ingresso.codigo_curto)],
            "backFields": [campo("local", "Local", agenda.endereco(s)),
                           campo("aviso", "Na portaria", "A primeira leitura do QR Code vale; não compartilhe.")],
        },
    }
    if ingresso.eh_meia:
        dados["eventTicket"]["backFields"].append(campo("meia", "Meia-entrada", "Leve o documento que comprova a meia-entrada."))
    if s.local.latitude is not None and s.local.longitude is not None:
        dados["locations"] = [{"latitude": float(s.local.latitude), "longitude": float(s.local.longitude)}]
    if ingresso.situacao == Ingresso.Situacao.CANCELADO:
        dados["voided"] = True
    return dados


def _imagem(tamanho, cor, produtora):
    """Ícone e logo: o logo PNG da produtora, se houver; senão um quadrado na cor da produtora."""
    largura, altura = tamanho
    fundo = Image.new("RGBA", tamanho, cor)
    if produtora and produtora.logo and produtora.logo.name.lower().endswith(".png"):
        try:
            with produtora.logo.open("rb") as f:
                logo = Image.open(f).convert("RGBA")
                logo.thumbnail((largura, altura))
                fundo.paste(logo, ((largura - logo.width) // 2, (altura - logo.height) // 2), logo)
        except (OSError, ValueError):
            pass
    else:
        ImageDraw.Draw(fundo).rectangle([0, 0, largura - 1, altura - 1], outline="white", width=max(largura // 20, 1))
    saida = io.BytesIO()
    fundo.save(saida, format="PNG")
    return saida.getvalue()


def pkpass(ingresso, cfg=None):
    """Bytes do arquivo .pkpass assinado."""
    cfg = cfg or config()
    produtora = _produtora()
    cor = _cor(produtora)
    arquivos = {"pass.json": json.dumps(pass_json(ingresso, cfg), ensure_ascii=False).encode()}
    for nome, tamanho in (("icon.png", (29, 29)), ("icon@2x.png", (58, 58)), ("logo.png", (50, 50)), ("logo@2x.png", (100, 100))):
        arquivos[nome] = _imagem(tamanho, cor, produtora)
    manifesto = json.dumps({n: hashlib.sha1(d).hexdigest() for n, d in arquivos.items()}, sort_keys=True).encode()  # noqa: S324 — exigido pela Apple
    certificado = x509.load_pem_x509_certificate(cfg.apple_certificado.encode())
    chave = serialization.load_pem_private_key(cfg.apple_chave_privada.encode(), password=None)
    wwdr = x509.load_pem_x509_certificate(cfg.apple_wwdr.encode())
    assinatura = (pkcs7.PKCS7SignatureBuilder().set_data(manifesto).add_signer(certificado, chave, hashes.SHA256())
                  .add_certificate(wwdr).sign(serialization.Encoding.DER, [pkcs7.PKCS7Options.DetachedSignature]))
    saida = io.BytesIO()
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, dados in arquivos.items():
            z.writestr(nome, dados)
        z.writestr("manifest.json", manifesto)
        z.writestr("signature", assinatura)
    return saida.getvalue()


def texto_email(ingresso, link_ingresso):
    """Trecho do e-mail do ingresso: os links da Carteira, só quando configurada."""
    cfg = config()
    botoes = disponivel(ingresso, cfg)
    linhas = []
    if botoes["google"]:
        linhas.append(f"Adicionar à Carteira do Google: {link_google(ingresso, cfg)}")
    if botoes["apple"]:
        base, _, chave = link_ingresso.partition("?")
        linhas.append(f"Adicionar à Apple Wallet: {base.rstrip('/')}/carteira.pkpass{'?' + chave if chave else ''}")
    return ("\nGuarde o ingresso no celular:\n" + "\n".join(linhas) + "\n") if linhas else ""
