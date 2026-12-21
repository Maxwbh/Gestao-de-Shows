"""Cortesias via cupom — E03 (HU-035).

A cortesia é um cupom de 100% (gratuito), de uso único e nominal: só a conta de
comprador com o e-mail convidado usa (``servicos.validar_para``). Vale na Inteira,
em qualquer sessão do evento. Não reserva lugar: o ingresso ocupa a capacidade só
quando o convidado compra com o cupom, por R$ 0,00, na tela de compra normal.

Situação mostrada: Enviado (aguardando a compra), Usado, Pausado, Cancelado,
Expirado, ou Não enviado (o e-mail falhou; ``Reenviar`` tenta de novo).
"""
import logging
from urllib.parse import quote
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import EmailMessage
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from comunicacao.models import EnvioEmail, ModeloEmail

from . import rapido
from .models import Cupom, UsoCupom

log = logging.getLogger(__name__)

MODELO = {
    "nome": "Cortesia",
    "assunto": "{evento}: você ganhou uma cortesia",
    "corpo": ("Olá, {nome}.\n\nVocê ganhou um ingresso de cortesia (Inteira) para o {evento}. Sessões:\n{sessoes}\n\n"
              "Seu cupom: {codigo}\nEle vale 1 ingresso, em qualquer sessão, e só funciona na conta com este e-mail.\n\n"
              "Para garantir o seu lugar, entre (ou crie a conta) e compre por R$ 0,00: {link}\n"),
}
SITUACOES = {
    "enviado": "Enviado", "nao_enviado": "Não enviado", "usado": "Usado", "pausado": "Pausado",
    "cancelado": "Cancelado", "expirado": "Expirado",
}


class CortesiaRecusada(Exception):
    pass


def do_evento(evento):
    """Todas as cortesias do evento, inclusive as usadas e canceladas (usuário, 04/12/2026)."""
    return Cupom.objects.filter(eventos=evento, origem=Cupom.Origem.CORTESIA).order_by("-criado_em", "-pk")


def situacao(cupom, agora):
    if cupom.situacao == Cupom.Situacao.CANCELADO:
        return "cancelado"
    if cupom.usos_feitos:
        return "usado"
    if cupom.situacao == Cupom.Situacao.EXPIRADO or (cupom.valido_ate and cupom.valido_ate <= agora):
        return "expirado"
    if cupom.situacao == Cupom.Situacao.PAUSADO:
        return "pausado"
    return "enviado" if cupom.enviado_em else "nao_enviado"


def linha(cupom, agora):
    s = situacao(cupom, agora)
    uso = (UsoCupom.objects.filter(cupom=cupom).exclude(situacao=UsoCupom.Situacao.DEVOLVIDO)
           .select_related("pedido", "item").first()) if s == "usado" else None
    return {
        "cupom": cupom, "situacao": s, "situacao_texto": SITUACOES[s], "uso": uso,
        "pode_pausar": s in ("enviado", "nao_enviado"), "pode_retomar": s == "pausado",
        "pode_cancelar": s in ("enviado", "nao_enviado", "pausado"), "pode_reenviar": s in ("enviado", "nao_enviado"),
    }


def resumo(cupons, agora):
    contagem = {k: 0 for k in SITUACOES}
    for c in cupons:
        contagem[situacao(c, agora)] += 1
    return contagem


def validar(nome, email):
    erros = {}
    nome, email = nome.strip(), email.strip().lower()
    if not nome:
        erros["nome"] = "Informe o nome do convidado."
    if not email:
        erros["email"] = "Informe o e-mail do convidado."
    else:
        try:
            validate_email(email)
        except ValidationError:
            erros["email"] = "E-mail inválido."
    return nome, email, erros


def _novo_codigo(evento):
    for _ in range(10):
        codigo = rapido.gerar_codigo(evento).replace("-", "-CORT-", 1)
        if not Cupom.objects.filter(codigo_normalizado=codigo).exists():
            return codigo
    raise CortesiaRecusada("Não foi possível gerar um código livre. Tente de novo.")


def emitir(evento, nome, email, usuario, cota=""):
    """Cria o cupom de cortesia e manda o e-mail ao convidado. Devolve (cupom, enviado)."""
    from eventos import publicacao

    for _ in range(3):
        try:
            with transaction.atomic():
                cupom = Cupom.objects.create(
                    codigo=_novo_codigo(evento), origem=Cupom.Origem.CORTESIA, tipo_desconto="gratuito",
                    vale_para=Cupom.ValePara.SO_INTEIRA, limite_usos=1, destinatario_nome=nome, destinatario_email=email,
                    criado_por=usuario, cota_incentivo=cota,
                )
                cupom.eventos.add(evento)
                depois = {"cupom": cupom.codigo, "email": email, **({"cota": cota} if cota else {})}
                publicacao.auditar(usuario, "cortesia.emitir", evento, depois)
            break
        except IntegrityError:  # código gerado ao mesmo tempo por outra emissão: tenta outro
            continue
    else:
        raise CortesiaRecusada("Não foi possível gerar um código livre. Tente de novo.")
    return cupom, enviar(cupom, evento)


def _modelo():
    modelo, _ = ModeloEmail.objects.get_or_create(codigo=ModeloEmail.Codigo.CORTESIA, defaults={**MODELO, "sistema": True})
    return modelo


def _preencher(texto, valores):
    for chave, valor in valores.items():
        texto = texto.replace("{" + chave + "}", str(valor))
    return texto


def enviar(cupom, evento, reenvio=False):
    """Manda o e-mail com o código; marca ``enviado_em`` no 1º envio que der certo. Devolve True se enviou."""
    from comunicacao.avisos import _linhas_sessoes

    modelo = _modelo()
    pagina = f"{settings.SITE_URL}{reverse('pagina_evento', args=[evento.slug])}"
    valores = {"nome": cupom.destinatario_nome, "evento": evento.nome, "codigo": cupom.codigo,
               "sessoes": _linhas_sessoes(evento) or "- data e local a definir",
               "link": f"{pagina}?cupom={quote(cupom.codigo)}"}
    assunto = _preencher(modelo.assunto, valores)[:200]
    chave = f"cortesia:{cupom.pk}:" + (f"reenvio:{uuid4().hex}" if reenvio else "envio")
    envio, _ = EnvioEmail.objects.get_or_create(
        chave_idempotencia=chave,
        defaults={"modelo": modelo, "destinatario_email": cupom.destinatario_email, "evento": evento, "assunto": assunto},
    )
    if envio.situacao == EnvioEmail.Situacao.ENVIADO:
        return True
    envio.tentativas += 1
    try:
        EmailMessage(assunto, _preencher(modelo.corpo, valores), to=[cupom.destinatario_email]).send()
    except Exception as erro:  # noqa: BLE001 — a falha fica registrada; a equipe usa Reenviar
        log.warning("email_falhou envio=%s erro=%s", envio.pk, type(erro).__name__)
        envio.situacao, envio.erro = EnvioEmail.Situacao.FALHOU, f"{type(erro).__name__}: {erro}"[:2000]
        envio.save(update_fields=["situacao", "erro", "tentativas"])
        return False
    agora = timezone.now()
    envio.situacao, envio.erro, envio.enviado_em = EnvioEmail.Situacao.ENVIADO, "", agora
    envio.save(update_fields=["situacao", "erro", "enviado_em", "tentativas"])
    Cupom.objects.filter(pk=cupom.pk, enviado_em__isnull=True).update(enviado_em=agora)
    return True


@transaction.atomic
def mudar(evento, cupom_id, acao, usuario, agora):
    """Pausar, retomar ou cancelar, só enquanto não foi usado. Devolve o cupom ou levanta CortesiaRecusada."""
    from eventos import publicacao

    cupom = do_evento(evento).select_for_update().get(pk=cupom_id)
    li = linha(cupom, agora)
    novo = {"pausar": (li["pode_pausar"], Cupom.Situacao.PAUSADO),
            "retomar": (li["pode_retomar"], Cupom.Situacao.ATIVO),
            "cancelar": (li["pode_cancelar"], Cupom.Situacao.CANCELADO)}.get(acao)
    if novo is None or not novo[0]:
        raise CortesiaRecusada(f"Esta cortesia está {li['situacao_texto'].lower()} e não pode ser alterada assim.")
    antes = cupom.situacao
    # O UPDATE condicional garante que um uso feito agora não é cancelado por baixo.
    if not Cupom.objects.filter(pk=cupom.pk, usos_feitos=0).update(situacao=novo[1]):
        raise CortesiaRecusada("Esta cortesia acabou de ser usada.")
    publicacao.auditar(usuario, f"cortesia.{acao}", evento, {"cupom": cupom.codigo, "situacao": novo[1]}, {"situacao": antes})
    cupom.refresh_from_db()
    return cupom
