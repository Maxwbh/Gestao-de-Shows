"""Emissão e entrega do ingresso (HU-056, HU-121, HU-122).

1. Na confirmação do pedido (mesma transação), cada item ganha um Ingresso
   ``emitindo`` com o código curto e o QR assinado já definidos.
2. Depois do commit, a tarefa ``emitir_pedido`` gera o PDF de cada ingresso
   e o marca ``disponivel``; falha → ``falha`` com o erro. O código e o QR
   nunca mudam numa nova tentativa.
3. Em seguida, cada participante recebe o próprio ingresso por e-mail, com o
   PDF anexo e o link para abrir. Cada envio fica em ``EnvioEmail``, separado
   da emissão: e-mail que falha não tira o ingresso de Meus ingressos.
4. A varredura ``retomar_emissoes`` (beat, 5 min) pega emissões paradas ou com
   falha e e-mails que falharam.

O PDF é gerado na hora em que é pedido (download ou anexo), a partir dos dados
gravados: assim não fica arquivo de ingresso exposto em MEDIA.
"""
import io
import logging
import secrets
from datetime import timedelta
from urllib.parse import urlencode

import segno
from django.conf import settings
from django.core import signing
from django.db import transaction
from django.db.models import F
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from comum import datas, email_html
from comunicacao.models import EnvioEmail, ModeloEmail

from . import agenda, carteira
from .models import Ingresso

log = logging.getLogger(__name__)

PREFIXO = "GS1"
ALFABETO = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # sem 0/O, 1/I/L: lido em voz alta na portaria (HU-071)
SAL_QR = "pedidos.qr"
SAL_ACESSO = "pedidos.ingresso.acesso"
MAX_TENTATIVAS_EMISSAO = 10
MAX_TENTATIVAS_EMAIL = 5


# --- Código curto e QR assinado ---

def novo_codigo():
    return "".join(secrets.choice(ALFABETO) for _ in range(8))


def _assinatura(codigo):
    return salted_hmac(SAL_QR, codigo, algorithm="sha256").hexdigest()[:32]


def token_qr(codigo):
    """Conteúdo do QR: prefixo, código curto e HMAC. Não dá para adivinhar sem a chave."""
    return f"{PREFIXO}.{codigo}.{_assinatura(codigo)}"


def verificar_qr(token):
    """Código curto, se a assinatura confere; senão None (portaria, HU-070)."""
    partes = (token or "").strip().split(".")
    if len(partes) != 3 or partes[0] != PREFIXO:
        return None
    return partes[1] if constant_time_compare(partes[2], _assinatura(partes[1])) else None


def dados_novo_ingresso():
    codigo = novo_codigo()
    return {"codigo_curto": codigo, "qr_token": token_qr(codigo)}


# --- Link de acesso do e-mail (o participante pode não ter conta) ---

def _sal_acesso(ingresso):
    # O e-mail entra no sal: corrigido o e-mail (HU-061), o link enviado ao endereço antigo deixa de abrir.
    return f"{SAL_ACESSO}:{ingresso.participante_email.strip().lower()}"


def link_acesso(ingresso):
    chave = signing.dumps(ingresso.pk, salt=_sal_acesso(ingresso))
    return f"{settings.SITE_URL}{reverse('pedidos:ingresso', args=[ingresso.codigo_curto])}?a={chave}"


def acesso_valido(ingresso, chave):
    try:
        return signing.loads(chave or "", salt=_sal_acesso(ingresso)) == ingresso.pk
    except signing.BadSignature:
        return False


# --- Textos do ingresso ---

def detalhes(ingresso):
    sessao = ingresso.sessao
    local = sessao.local
    item = ingresso.item
    fuso = sessao.evento.fuso_horario  # horário do evento, não o do servidor
    return {
        "evento": sessao.evento.nome,
        "sessao": datas.exibir(sessao.inicio, fuso),
        "abertura": datas.exibir(sessao.abertura_portoes, fuso)[-5:] if sessao.abertura_portoes else "a confirmar",
        "local": f"{local.nome} — {local.logradouro}{', ' + local.numero if local.numero else ''}, {local.cidade}/{local.uf}",
        "tipo": item.tipo_entrada.nome,
        "participante": ingresso.participante_nome,
        "codigo": ingresso.codigo_curto,
        "pedido": item.pedido.numero,
        "meia": ingresso.eh_meia,
    }


def situacao_texto(ingresso):
    if ingresso.situacao == Ingresso.Situacao.DISPONIVEL:
        return "Válido para a entrada"
    if ingresso.situacao == Ingresso.Situacao.USADO:
        entrada = getattr(ingresso, "entrada", None)
        quando = entrada.registrada_em if entrada else ingresso.atualizado_em
        return f"Usado em {datas.exibir(quando, ingresso.sessao.evento.fuso_horario)}"
    if ingresso.situacao == Ingresso.Situacao.CANCELADO:
        return "Cancelado"
    return "Emitindo ingresso"


def mostra_qr(ingresso):
    return ingresso.situacao in (Ingresso.Situacao.DISPONIVEL, Ingresso.Situacao.USADO)


# --- PDF ---

def _latin1(texto):
    """As fontes padrão do PDF são Latin-1: troca o que não cabe (travessão, aspas curvas)."""
    trocas = {"—": "-", "–": "-", "“": '"', "”": '"', "’": "'", "…": "...", "·": "-"}
    texto = "".join(trocas.get(c, c) for c in str(texto))
    return texto.encode("latin-1", "replace").decode("latin-1")


def _credito_pdf(doc, ingresso):
    """Marcas e texto de crédito do evento incentivado no PDF (HU-191)."""
    from incentivo.servicos import divulgacao

    d = divulgacao(ingresso.sessao.evento, "ingresso")
    if not d:
        return
    doc.ln(4)
    doc.set_font("Helvetica", "B", 10)
    if d["marcas"]:
        doc.multi_cell(0, 6, _latin1(" · ".join(m["nome"] for m in d["marcas"])), new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Helvetica", "", 9)
    partes = [d["texto"]] + ([f"Projeto {d['projeto']}"] if d["projeto"] else [])
    doc.multi_cell(0, 5, _latin1(" ".join(x for x in partes if x)), new_x="LMARGIN", new_y="NEXT")


def pdf(ingresso):
    """PDF do ingresso, com o mesmo conteúdo da tela (HU-056). Devolve bytes."""
    from fpdf import FPDF

    d = detalhes(ingresso)
    doc = FPDF(format="A4", unit="mm")
    doc.set_title(_latin1(f"Ingresso {d['codigo']} - {d['evento']}"))
    doc.set_author("Gestão de Shows")
    _pagina(doc, ingresso, d)
    return bytes(doc.output())


def pdf_varios(ingressos):
    """Vários ingressos num PDF, um por página (lote de cortesias da entidade, HU-193)."""
    from fpdf import FPDF

    doc = FPDF(format="A4", unit="mm")
    doc.set_title("Ingressos")
    doc.set_author("Gestão de Shows")
    for ingresso in ingressos:
        _pagina(doc, ingresso, detalhes(ingresso))
    return bytes(doc.output())


def _pagina(doc, ingresso, d):
    doc.add_page()
    doc.set_auto_page_break(False)
    doc.set_font("Helvetica", "B", 20)
    doc.multi_cell(0, 10, _latin1(d["evento"]), new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Helvetica", "", 12)
    doc.cell(0, 8, _latin1(d["sessao"]), new_x="LMARGIN", new_y="NEXT")
    doc.ln(4)
    if mostra_qr(ingresso):
        png = io.BytesIO()
        segno.make(ingresso.qr_token, error="q").save(png, kind="png", scale=10, border=2)
        png.seek(0)
        doc.image(png, x=55, w=100, h=100)
    else:
        doc.set_font("Helvetica", "B", 16)
        doc.cell(0, 20, _latin1(situacao_texto(ingresso)), align="C", new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Courier", "B", 18)
    doc.cell(0, 10, d["codigo"], align="C", new_x="LMARGIN", new_y="NEXT")
    doc.ln(4)
    for rotulo, valor in (("Participante", d["participante"]), ("Tipo", d["tipo"]), ("Abertura dos portões", d["abertura"]),
                          ("Local", d["local"]), ("Pedido", f"#{d['pedido']}"), ("Situação", situacao_texto(ingresso))):
        doc.set_font("Helvetica", "B", 11)
        doc.cell(48, 7, _latin1(rotulo))
        doc.set_font("Helvetica", "", 11)
        doc.multi_cell(0, 7, _latin1(valor), new_x="LMARGIN", new_y="NEXT")
    if d["meia"]:
        doc.ln(3)
        doc.set_font("Helvetica", "B", 11)
        doc.multi_cell(0, 7, _latin1("Leve o documento que comprova a meia-entrada."), new_x="LMARGIN", new_y="NEXT")
    _credito_pdf(doc, ingresso)
    doc.ln(6)
    doc.set_font("Helvetica", "", 9)
    doc.multi_cell(0, 5, _latin1("Um ingresso = uma pessoa = uma entrada. Não compartilhe o QR Code: a primeira leitura vale. "
                                 "O comprovante de pagamento não serve para entrar."), new_x="LMARGIN", new_y="NEXT")


# --- Emissão ---

def _carregar(ingresso_id):
    return Ingresso.objects.select_related(
        "sessao__evento_local__evento", "sessao__evento_local__local", "item__tipo_entrada", "item__pedido__comprador"
    ).get(pk=ingresso_id)


def emitir(ingresso_id):
    """Emite um ingresso ``emitindo`` ou ``falha``. Devolve True se ficou disponível."""
    if Ingresso.objects.filter(pk=ingresso_id, situacao__in=["emitindo", "falha"]).update(
            tentativas_emissao=F("tentativas_emissao") + 1) != 1:
        return Ingresso.objects.filter(pk=ingresso_id, situacao="disponivel").exists()
    ingresso = _carregar(ingresso_id)
    try:
        pdf(ingresso)  # confere que o ingresso pode ser gerado com os dados gravados
    except Exception as erro:  # noqa: BLE001 — qualquer erro vira falha reprocessável (HU-122)
        log.exception("emissao_falhou ingresso=%s", ingresso_id)
        Ingresso.objects.filter(pk=ingresso_id, situacao__in=["emitindo", "falha"]).update(
            situacao="falha", erro_emissao=f"{type(erro).__name__}: {erro}"[:2000])
        return False
    return Ingresso.objects.filter(pk=ingresso_id, situacao__in=["emitindo", "falha"]).update(
        situacao="disponivel", emitido_em=timezone.now(), erro_emissao="") == 1


# O mesmo texto das migrações do modelo (comunicacao 0003, 0007 e 0008): é o "Restaurar texto padrão".
MODELO_CONFIRMACAO = {
    "nome": "Confirmação do pedido com ingresso", "assunto": "Ingresso de {nome_curto} · {quando_curto} · #{pedido}",
    "corpo": ("Olá, {nome}.\n\nAbrir meu ingresso: {link_ingresso}\nO link é pessoal. Para usar o ingresso sem internet, "
              "salve o PDF anexo.\n\nEvento: {evento}\nSessão: {sessao}\nAbertura dos portões: {abertura}\nLocal: {local}\n"
              "Tipo: {tipo}\nCódigo do ingresso: {codigo}\n{carteira}{adicionar_agenda}{aviso_meia}{aviso_conta}\n"
              "Pedido #{pedido}. {contato}\n"),
}

# Resumo ao comprador depois da emissão: as sessões e o total, sem os ingressos de terceiros (EM-05).
MODELO_RESUMO = {
    "nome": "Resumo do pedido confirmado (comprador)", "assunto": "Compra confirmada · {itens_curto} · #{pedido}",
    "corpo": ("Olá, {nome}. Sua compra foi confirmada.\n\n{sessoes}\n\nTotal do pedido: {total}\n\n"
              "Cada ingresso vai ao e-mail informado para o participante. No pedido você confere o envio de cada um ou "
              "pede o reenvio.\n\nVer meu pedido: {link}\n\n{contato}\n"),
}


def contato():
    """'Dúvidas? Entre em contato com a produtora' com o e-mail e o telefone cadastrados (responder o e-mail também chega a ela)."""
    from configuracoes.servicos import atual

    p = atual()
    meios = [m for m in (p.email_contato, p.telefone) if m] if p else []
    return "Dúvidas? Entre em contato com a produtora" + (f": {' · '.join(meios)}." if meios else ".")


MESES_CURTOS = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]


def _hora(dt):
    return f"{dt:%H}h{dt:%M}" if dt.minute else f"{dt:%H}h"


def quando_curto(sessao):
    """'01/01 às 19h' no fuso do evento (assunto do ingresso)."""
    from zoneinfo import ZoneInfo

    dt = sessao.inicio.astimezone(ZoneInfo(sessao.evento.fuso_horario))
    return f"{dt:%d/%m} às {_hora(dt)}"


def nome_curto(ingresso):
    """'Ana S.' no assunto; se outro ingresso da mesma sessão do pedido ficar igual, o número dele."""
    def curto(nome):
        partes = nome.split() or ["Participante"]
        if len(partes) == 1:
            return partes[0].title()
        ultimo = partes[-1]
        return f"{partes[0].title()} {ultimo if ultimo[0].isdigit() else ultimo[0].upper() + '.'}"

    meu = curto(ingresso.participante_nome)
    iguais = [i.pk for i in Ingresso.objects.filter(item__pedido_id=ingresso.item.pedido_id, sessao_id=ingresso.sessao_id)
              .order_by("item_id") if curto(i.participante_nome) == meu]
    return f"{meu} ({iguais.index(ingresso.pk) + 1})" if len(iguais) > 1 and ingresso.pk in iguais else meu


def destaque(ingresso):
    """Cartão do ingresso no topo do HTML: data, evento, participante e o tipo de entrada (discreto)."""
    from zoneinfo import ZoneInfo

    dt = ingresso.sessao.inicio.astimezone(ZoneInfo(ingresso.sessao.evento.fuso_horario))
    return {"sobre": f"{dt:%d} {MESES_CURTOS[dt.month - 1]} {dt:%Y} · {_hora(dt)}", "titulo": ingresso.sessao.evento.nome,
            "nome": ingresso.participante_nome,
            "selo": (ingresso.item.tipo_entrada.rotulo_curto or ingresso.item.tipo_entrada.nome)
            if ingresso.item.tipo_entrada else ""}


def primeiro_nome(ingresso):
    """Primeiro nome no assunto; com o mesmo primeiro nome na mesma sessão do pedido, o número do ingresso."""
    nome = (ingresso.participante_nome.split() or ["Participante"])[0].title()
    iguais = [i.pk for i in Ingresso.objects.filter(item__pedido_id=ingresso.item.pedido_id, sessao_id=ingresso.sessao_id)
              .order_by("item_id") if (i.participante_nome.split() or [""])[0].lower() == nome.lower()]
    return f"{nome} ({iguais.index(ingresso.pk) + 1})" if len(iguais) > 1 and ingresso.pk in iguais else nome


def sessoes_do_pedido(pedido):
    """Por evento e sessão, com a quantidade (2 + 1 + 1 + 1)."""
    from .participantes import ordenar

    itens = ordenar(pedido.itens.filter(tipo="ingresso").exclude(sessao=None).select_related("sessao__evento_local__evento"))
    eventos = {}
    for i in itens:
        sessoes = eventos.setdefault(i.sessao.evento.nome, {})
        chave = datas.exibir(i.sessao.inicio, i.sessao.evento.fuso_horario)
        sessoes[chave] = sessoes.get(chave, 0) + 1
    blocos = []
    for nome, sessoes in eventos.items():
        linhas = [f"- {quando} · {n} ingresso{'s' if n != 1 else ''}" for quando, n in sessoes.items()]
        blocos.append(nome + "\n" + "\n".join(linhas))
    return "\n\n".join(blocos)


def enviar_resumo(pedido_id):
    """Um e-mail ao comprador por pedido confirmado. Não vai quando o único ingresso é do próprio comprador."""
    from comunicacao.lembretes import _compra
    from kits.servicos import _enviar, _modelo, brl

    from .models import Pedido

    pedido = Pedido.objects.select_related("comprador").get(pk=pedido_id)
    if pedido.situacao != Pedido.Situacao.CONFIRMADO or pedido.tipo == Pedido.Tipo.KITS:
        return False
    ingressos = list(Ingresso.objects.filter(item__pedido=pedido).select_related("sessao__evento_local__evento"))
    if not ingressos:
        return False
    comprador = pedido.comprador.email.strip().lower()
    if len(ingressos) == 1 and ingressos[0].participante_email.strip().lower() == comprador:
        return False
    evento = ingressos[0].sessao.evento
    from comunicacao.lembretes import _itens_curto

    valores = {"nome": (pedido.comprador.nome or pedido.comprador.email).split()[0], "pedido": pedido.numero,
               "compra": _compra(pedido), "itens_curto": _itens_curto(pedido),
               "sessoes": sessoes_do_pedido(pedido), "total": brl(pedido.total) if pedido.total else "sem custo",
               "link": settings.SITE_URL + reverse("pedidos:pedido", args=[pedido.numero]), "contato": contato()}
    return _enviar(_modelo(ModeloEmail.Codigo.RESUMO_PEDIDO, MODELO_RESUMO), f"pedido:{pedido.pk}:resumo",
                   pedido.comprador.email, valores, evento, pedido=pedido, usuario=pedido.comprador)


def aviso_documento(ingresso):
    """Orientação do documento conforme a regra do tipo de entrada, sem presumir que toda categoria seja meia."""
    tipo = ingresso.item.tipo_entrada
    if not (ingresso.eh_meia or tipo.exige_conferencia_portaria):
        return ""
    docs = " ".join(tipo.documentos_aceitos.split())
    if docs:
        return f"\nLeve o documento para a conferência na entrada ({tipo.nome}): {docs}\n"
    return f"\nLeve o documento que comprova o direito ao ingresso {tipo.nome}.\n"


def aviso_conta(ingresso):
    """Para quem ganhou o ingresso: criar conta ou entrar para vê-lo no site (HU-067). Vazio para o comprador."""
    from contas.models import Usuario

    email = ingresso.participante_email.strip().lower()
    if email == ingresso.item.pedido.comprador.email.strip().lower():
        return ""
    meus = reverse("pedidos:meus_ingressos")
    if Usuario.objects.filter(email__iexact=email).exists():
        link = f"{settings.SITE_URL}{reverse('login')}?{urlencode({'next': meus})}"
        return f"\nEntre na sua conta para ver o ingresso no site:\n{link}\n"
    link = f"{settings.SITE_URL}{reverse('criar_conta')}?{urlencode({'email': email, 'next': meus})}"
    return f"\nCrie sua conta com este e-mail para ver o ingresso no site:\n{link}\n"


def _modelo():
    modelo, _ = ModeloEmail.objects.get_or_create(
        codigo=ModeloEmail.Codigo.CONFIRMACAO_PEDIDO, defaults={**MODELO_CONFIRMACAO, "corpo_padrao": MODELO_CONFIRMACAO["corpo"],
                                                               "sistema": True})
    return modelo


def _preencher(texto, valores):
    for chave, valor in valores.items():
        texto = texto.replace("{" + chave + "}", str(valor))
    return texto


def enviar(ingresso_id, chave="confirmacao", aceitar_usado=False):
    """Manda o ingresso ao participante, uma vez por chave (HU-056). Devolve a situação do envio.

    ``chave`` distingue o envio da confirmação dos reenvios pedidos pela equipe (HU-101).
    ``aceitar_usado``: venda na bilheteria, em que o ingresso já sai com a entrada feita (HU-085).

    Tudo dentro de uma transação com o ingresso travado (a correção de e-mail usa a mesma trava): o e-mail
    sai só para o destinatário vigente. Uma tentativa que falhou para um endereço já corrigido é cancelada,
    sem mandar PDF, convite nem link ao endereço antigo."""
    from incentivo.servicos import texto_email

    with transaction.atomic():
        Ingresso.objects.select_for_update().filter(pk=ingresso_id).exists()
        ingresso = _carregar(ingresso_id)
        validas = (Ingresso.Situacao.DISPONIVEL, Ingresso.Situacao.USADO) if aceitar_usado else (Ingresso.Situacao.DISPONIVEL,)
        if ingresso.situacao not in validas:
            return None
        modelo = _modelo()
        d = detalhes(ingresso)
        link = link_acesso(ingresso)
        valores = {**d, "nome": d["participante"], "link_ingresso": link,
                   "adicionar_agenda": agenda.texto_email(ingresso.sessao), "carteira": carteira.texto_email(ingresso, link),
                   "aviso_meia": aviso_documento(ingresso), "aviso_conta": aviso_conta(ingresso),
                   "primeiro_nome": primeiro_nome(ingresso), "contato": contato(), "nome_curto": nome_curto(ingresso),
                   "quando_curto": quando_curto(ingresso.sessao)}
        assunto = _preencher(modelo.assunto, valores)[:200]
        envio, _ = EnvioEmail.objects.get_or_create(
            chave_idempotencia=f"ingresso:{ingresso.pk}:{chave}",
            defaults={"modelo": modelo, "destinatario_email": ingresso.participante_email, "usuario": ingresso.item.pedido.comprador,
                      "evento": ingresso.sessao.evento, "pedido": ingresso.item.pedido, "ingresso": ingresso, "assunto": assunto},
        )
        # A linha fica bloqueada durante o envio: dois workers não mandam o mesmo e-mail.
        envio = EnvioEmail.objects.select_for_update().get(pk=envio.pk)
        if envio.situacao in (EnvioEmail.Situacao.ENVIADO, EnvioEmail.Situacao.CANCELADO):
            return envio.situacao
        if envio.destinatario_email.strip().lower() != ingresso.participante_email.strip().lower():
            envio.situacao, envio.erro = EnvioEmail.Situacao.CANCELADO, "Destinatário corrigido depois desta tentativa."
            envio.save(update_fields=["situacao", "erro"])
            return envio.situacao
        envio.tentativas += 1
        try:
            corpo = _preencher(modelo.corpo, valores) + texto_email(ingresso.sessao.evento)
            mensagem = email_html.mensagem(assunto, corpo, to=[envio.destinatario_email], destaque=destaque(ingresso))
            mensagem.attach(f"ingresso-{ingresso.codigo_curto}.pdf", pdf(ingresso), "application/pdf")
            # Convite da sessão (HU-045): o mesmo identificador nos avisos de adiamento e cancelamento.
            mensagem.attach("agenda.ics", agenda.ics([ingresso.sessao]), "text/calendar; method=PUBLISH; charset=utf-8")
            if not mensagem.send():
                raise RuntimeError("o transporte não aceitou a mensagem")
        except Exception as erro:  # noqa: BLE001 — falha de envio fica registrada e é retomada (HU-122)
            log.warning("email_falhou envio=%s erro=%s", envio.pk, type(erro).__name__)
            envio.situacao, envio.erro = EnvioEmail.Situacao.FALHOU, f"{type(erro).__name__}: {erro}"[:2000]
        else:
            envio.situacao, envio.erro, envio.enviado_em = EnvioEmail.Situacao.ENVIADO, "", timezone.now()
            envio.assunto = assunto
        envio.save(update_fields=["situacao", "erro", "enviado_em", "tentativas", "assunto"])
    return envio.situacao


def emitir_e_enviar(pedido_id):
    resultado = {"emitidos": 0, "enviados": 0}
    for pk in Ingresso.objects.filter(item__pedido_id=pedido_id).order_by("pk").values_list("pk", flat=True):
        if emitir(pk):
            resultado["emitidos"] += 1
            if enviar(pk) == EnvioEmail.Situacao.ENVIADO:
                resultado["enviados"] += 1
    if resultado["emitidos"]:
        try:
            enviar_resumo(pedido_id)
        except Exception:  # noqa: BLE001 — o resumo não segura os ingressos; a varredura retoma
            log.exception("resumo_falhou pedido=%s", pedido_id)
    return resultado


def _chave(ingresso_pk, chave_idempotencia):
    return chave_idempotencia.removeprefix(f"ingresso:{ingresso_pk}:")


def retomar(agora=None):
    """Varredura (HU-122): emissões paradas há 2 min ou com falha, e e-mails que falharam."""
    agora = agora or timezone.now()
    parados = Ingresso.objects.filter(
        situacao__in=["emitindo", "falha"], atualizado_em__lte=agora - timedelta(minutes=2),
        tentativas_emissao__lt=MAX_TENTATIVAS_EMISSAO,
    ).values_list("pk", flat=True)[:200]
    emitidos = sum(1 for pk in list(parados) if emitir(pk) and enviar(pk) is not None)
    falhos = EnvioEmail.objects.filter(
        situacao=EnvioEmail.Situacao.FALHOU, ingresso__isnull=False, tentativas__lt=MAX_TENTATIVAS_EMAIL
    ).order_by("pk").values_list("ingresso_id", "chave_idempotencia")[:200]
    # Cada envio é retomado pela própria chave (confirmação, reenvio ou correção), não pela confirmação padrão.
    reenviados = sum(1 for pk, chave in list(falhos)
                     if enviar(pk, chave=_chave(pk, chave), aceitar_usado=_chave(pk, chave) == "bilheteria")
                     == EnvioEmail.Situacao.ENVIADO)
    return {"emitidos": emitidos, "reenviados": reenviados}


def agendar(pedido_id):
    """Depois do commit da confirmação: põe a emissão na fila. Se a fila falhar, a varredura retoma."""
    from .tasks import emitir_pedido

    def _enfileirar():
        try:
            emitir_pedido.delay(pedido_id)
        except Exception:  # noqa: BLE001
            log.exception("fila_indisponivel pedido=%s", pedido_id)

    transaction.on_commit(_enfileirar)
