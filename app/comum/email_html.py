"""Versão HTML dos e-mails, montada a partir do texto do modelo (o texto continua indo junto).

Os modelos seguem editáveis em texto simples (HU-173): o HTML só dá forma ao que já está escrito.
- "Rótulo: link" e o link sozinho depois de uma frase terminada em ":" viram botão; o 1º é o principal.
- Linhas "Rótulo: valor" seguidas viram um cartão de detalhes (sessão, local, tipo...).
- Linhas "- ..." viram lista; "- CODIGO: ..." destaca o código do cupom.
- Google Agenda, Outlook e as carteiras viram botões menores.
CSS em linha e tabelas: é o que os clientes de e-mail aceitam.
"""
import html
import re

from django.core.mail import EmailMultiAlternatives

URL = re.compile(r"https?://\S+")
LINHA_LINK = re.compile(r"^(?P<rotulo>.+?):\s*(?P<url>https?://\S+)$")
CHAVE_VALOR = re.compile(r"^(?P<chave>[A-ZÀ-Ú][\wÀ-ú ]{1,28}): (?P<valor>\S.*)$")
ITEM = re.compile(r"^- (?P<texto>.+)$")
CODIGO = re.compile(r"^(?P<codigo>[A-Z0-9][A-Z0-9-]{3,}): (?P<resto>.+)$")
MENORES = ("google agenda", "outlook", "carteira do google", "apple wallet")

AZUL, ESCURO, TEXTO, APOIO, LINHA, FUNDO = "#174bc6", "#102546", "#152748", "#506481", "#dae3ef", "#edf2f8"
FONTE = "font-family:system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;"


def _rotulo(frase, url):
    """Texto curto do botão a partir da frase que leva ao link."""
    f = frase.lower()
    if len(frase) <= 34 and not frase.endswith("."):
        return frase
    for chave, rotulo in (("crie sua conta", "Criar minha conta"), ("entre na sua conta", "Entrar na conta"),
                          ("pix", "Pagar ou ver o Pix"), ("carrinho", "Pôr no carrinho de novo"), ("kits", "Ver meus kits"),
                          ("cupom", "Usar este cupom"), ("reenvio", "Ver meu pedido"), ("pedido", "Ver o pedido"),
                          ("ingresso", "Abrir ingresso")):
        if chave in f:
            return rotulo
    return "Abrir link"


def _e(texto):
    return html.escape(texto, quote=True)


def _texto(linha):
    """Texto corrido, com os links curtos e clicáveis."""
    partes, pos = [], 0
    for m in URL.finditer(linha):
        partes.append(_e(linha[pos:m.start()]))
        url = m.group(0)
        curto = re.sub(r"^https?://", "", url)
        curto = curto if len(curto) <= 40 else curto[:38] + "…"
        partes.append(f'<a href="{_e(url)}" style="color:{AZUL};">{_e(curto)}</a>')
        pos = m.end()
    partes.append(_e(linha[pos:]))
    return "".join(partes)


class _Montagem:
    def __init__(self):
        self.partes = []
        self.botoes = 0

    def botao(self, rotulo, url, menor=False):
        if menor:
            self.partes.append(
                f'<a href="{_e(url)}" style="display:inline-block;margin:0 8px 8px 0;padding:8px 12px;border:1px solid {LINHA};'
                f'border-radius:8px;color:{AZUL};font-size:14px;font-weight:600;text-decoration:none;">{_e(rotulo)}</a>')
            return
        principal = self.botoes == 0
        self.botoes += 1
        estilo = (f"background:{AZUL};color:#ffffff;border:1px solid {AZUL};" if principal
                  else f"background:#ffffff;color:{AZUL};border:1px solid #c7d4e6;")
        self.partes.append(
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:16px 0;"><tr><td>'
            f'<a href="{_e(url)}" style="{estilo}display:block;padding:13px 16px;border-radius:9px;text-align:center;'
            f'font-size:16px;font-weight:650;text-decoration:none;{FONTE}">{_e(rotulo)}</a></td></tr></table>')

    def paragrafo(self, linha, apoio=False):
        cor = APOIO if apoio else TEXTO
        tam = "14px" if apoio else "16px"
        self.partes.append(f'<p style="margin:12px 0;color:{cor};font-size:{tam};line-height:1.5;">{_texto(linha)}</p>')

    def cartao(self, linhas_html):
        self.partes.append(
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:16px 0;background:#f2f6fc;'
            f'border-radius:12px;"><tr><td style="padding:14px 18px;font-size:15px;line-height:1.5;color:{TEXTO};">'
            + "".join(linhas_html) + "</td></tr></table>")


def _chave_valor(m):
    return (f'<p style="margin:6px 0;"><span style="display:block;color:{APOIO};font-size:13px;">{_e(m["chave"])}</span>'
            f'<strong style="color:#143d76;">{_texto(m["valor"])}</strong></p>')


def _item(texto, botao=None):
    c = CODIGO.match(texto)
    corpo = (f'<strong style="font-family:ui-monospace,Menlo,monospace;letter-spacing:.04em;color:#143d76;">{_e(c["codigo"])}</strong>'
             f'<br><span>{_texto(c["resto"])}</span>') if c else _texto(texto)
    extra = ""
    if botao:
        rotulo, url = botao
        extra = (f'<br><a href="{_e(url)}" style="display:inline-block;margin-top:8px;padding:8px 12px;background:{AZUL};'
                 f'color:#ffffff;border-radius:8px;font-size:14px;font-weight:600;text-decoration:none;">{_e(rotulo)}</a>')
    return f'<p style="margin:8px 0;padding:10px 0;border-bottom:1px solid {LINHA};">{corpo}{extra}</p>'


def _bloco(m, linhas):
    """Um parágrafo do texto (entre linhas em branco)."""
    i = 0
    while i < len(linhas):
        linha = linhas[i].strip()
        # Lista: "- item", com uma linha seguinte recuada opcional ("  Comprar com este cupom: link" ou situação).
        if ITEM.match(linha):
            itens = []
            titulo = None
            while i < len(linhas) and ITEM.match(linhas[i].strip()):
                texto = ITEM.match(linhas[i].strip())["texto"]
                botao, extra = None, ""
                if i + 1 < len(linhas) and linhas[i + 1].startswith("  "):
                    seguinte = linhas[i + 1].strip()
                    lk = LINHA_LINK.match(seguinte)
                    if lk:
                        botao = (lk["rotulo"], lk["url"])
                    else:
                        extra = seguinte
                    i += 1
                itens.append(_item(texto + (f" — {extra}" if extra else ""), botao))
                i += 1
            m.cartao(([titulo] if titulo else []) + itens)
            continue
        lk = LINHA_LINK.match(linha)
        if lk:
            rotulo = lk["rotulo"].strip()
            if any(p in rotulo.lower() for p in MENORES):
                m.botao(rotulo, lk["url"], menor=True)
            elif len(rotulo) > 34 or rotulo.endswith("."):
                m.paragrafo(rotulo + ":")
                m.botao(_rotulo(rotulo, lk["url"]), lk["url"])
            else:
                m.botao(_rotulo(rotulo, lk["url"]), lk["url"])
            i += 1
            continue
        if URL.fullmatch(linha):
            anterior = linhas[i - 1].strip() if i else ""
            m.botao(_rotulo(anterior.rstrip(":"), linha) if anterior.endswith(":") else "Abrir link", linha)
            i += 1
            continue
        # Frase terminada em ":" seguida do link sozinho: a frase fica, o link vira botão.
        if linha.endswith(":") and i + 1 < len(linhas) and URL.fullmatch(linhas[i + 1].strip()):
            m.paragrafo(linha)
            i += 1
            continue
        # Título seguido de lista (o evento e as sessões do resumo): um cartão com o título.
        if (i + 1 < len(linhas) and ITEM.match(linhas[i + 1].strip()) and not linha.endswith(":")
                and not CHAVE_VALOR.match(linha)):
            itens = [f'<p style="margin:0 0 6px;font-weight:700;color:#143d76;">{_e(linha)}</p>']
            i += 1
            while i < len(linhas) and ITEM.match(linhas[i].strip()):
                itens.append(f'<p style="margin:4px 0;">{_texto(ITEM.match(linhas[i].strip())["texto"])}</p>')
                i += 1
            m.cartao(itens)
            continue
        kv = CHAVE_VALOR.match(linha)
        if kv and not URL.search(linha):
            grupo = []
            while i < len(linhas):
                kv = CHAVE_VALOR.match(linhas[i].strip())
                if not kv or URL.search(linhas[i]):
                    break
                grupo.append(kv)
                i += 1
            if len(grupo) >= 2:
                m.cartao([_chave_valor(g) for g in grupo])
            else:
                m.paragrafo(linhas[i - 1].strip())
            continue
        if linha:
            m.paragrafo(linha)
        i += 1


def _cartao_ingresso(d):
    """Cartão azul do ingresso (data, evento, participante e o tipo de entrada, discreto)."""
    selo = (f' <span style="display:inline-block;margin-left:6px;padding:2px 8px;border-radius:6px;'
            f'background:rgba(255,255,255,.16);font-size:13px;font-weight:600;">{_e(d["selo"])}</span>') if d.get("selo") else ""
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:16px 0 4px;'
            f'background:#142f64;border-radius:14px;"><tr><td style="padding:18px 20px;color:#ffffff;{FONTE}">'
            f'<p style="margin:0;color:#a8eee4;font-size:13px;font-weight:700;letter-spacing:.04em;">{_e(d["sobre"])}</p>'
            f'<p style="margin:8px 0 12px;font-size:20px;line-height:1.25;font-weight:700;">{_e(d["titulo"])}</p>'
            f'<p style="margin:0;font-size:16px;"><strong>{_e(d["nome"])}</strong>{selo}</p></td></tr></table>')


def html_de(assunto, corpo, marca="Gestão de Shows", destaque=None, responde_para=False):
    m = _Montagem()
    if destaque:
        m.partes.append(_cartao_ingresso(destaque))
    blocos = [b.split("\n") for b in re.split(r"\n\s*\n", (corpo or "").strip())]
    for linhas in blocos:
        _bloco(m, [li.rstrip() for li in linhas if li.strip()])
    previa = next((b[0] for b in blocos[1:] if b and b[0].strip()), "")[:140]
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><title>{_e(assunto)}</title></head>
<body style="margin:0;padding:0;background:{FUNDO};{FONTE}">
<div style="display:none;max-height:0;overflow:hidden;">{_e(previa)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{FUNDO};">
<tr><td align="center" style="padding:16px 8px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"
 style="max-width:600px;background:#ffffff;border-radius:16px;overflow:hidden;">
<tr><td style="background:{ESCURO};padding:18px 24px;color:#ffffff;font-size:16px;font-weight:700;{FONTE}">{_e(marca)}</td></tr>
<tr><td style="padding:8px 24px 20px;{FONTE}">
<h1 style="margin:16px 0 8px;font-size:22px;line-height:1.25;color:{TEXTO};">{_e(assunto)}</h1>
{"".join(m.partes)}
</td></tr>
<tr><td style="padding:14px 24px;border-top:1px solid {LINHA};color:{APOIO};font-size:12px;line-height:1.5;{FONTE}">
Enviado automaticamente por {_e(marca)}. {RODAPE_RESPOSTA if responde_para else RODAPE_SEM_RESPOSTA}</td></tr>
</table></td></tr></table></body></html>"""


def _marca():
    try:
        from configuracoes.servicos import atual

        p = atual()
        return f"{p.nome_fantasia} · Gestão de Shows" if p and p.nome_fantasia else "Gestão de Shows"
    except Exception:  # noqa: BLE001 — sem cadastro (testes, instalação nova): só o nome do sistema
        return "Gestão de Shows"


RODAPE_RESPOSTA = "Se responder, sua mensagem vai para a produtora."
RODAPE_SEM_RESPOSTA = "Este endereço não recebe respostas."


def responder_para():
    """E-mail de contato da produtora (Configurações), para o "responder para"; vazio se não houver um válido."""
    from django.core.exceptions import ValidationError
    from django.core.validators import validate_email

    try:
        from configuracoes.servicos import atual

        p = atual()
        email = (p.email_contato or "").strip() if p else ""
    except Exception:  # noqa: BLE001 — sem cadastro (testes, instalação nova): sem "responder para"
        return ""
    try:
        validate_email(email)
    except ValidationError:
        return ""
    return email


def mensagem(assunto, corpo, to, destaque=None, **extra):
    """E-mail com o texto e a alternativa HTML (``destaque``: o cartão do ingresso no topo).

    A resposta do destinatário vai para o contato da produtora (decisão de 30/12/2026); sem contato
    cadastrado, o rodapé avisa que o endereço não recebe respostas.
    """
    if "reply_to" not in extra and (contato := responder_para()):
        extra["reply_to"] = [contato]
    msg = EmailMultiAlternatives(assunto, corpo, to=to, **extra)
    msg.attach_alternative(html_de(assunto, corpo, _marca(), destaque, bool(msg.reply_to)), "text/html")
    return msg
