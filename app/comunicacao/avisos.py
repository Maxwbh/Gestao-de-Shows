"""Avisos aos titulares de kit de um evento (HU-015, HU-164, HU-181; EP14).

O kit financia a produção antes de o evento ter data e local. Cada titular de cupom
de kit recebe, uma vez:

- "Data e local definidos", quando a 1ª sessão é cadastrada com o evento publicado;
- "Venda de ingressos aberta", na 1ª abertura da venda de ingressos (por botão ou
  por data), se ainda tiver usos: os códigos, os usos restantes e o link de compra.

Cada envio fica em ``EnvioEmail`` com chave de idempotência; quem já recebeu não
recebe de novo. Envio que falha (ou que ficou pendente) é retomado pela varredura
``retomar`` do beat, até ``MAX_TENTATIVAS``.
"""
import logging
from datetime import timedelta
from urllib.parse import quote

from django.conf import settings
from django.core.mail import EmailMessage
from django.db import transaction
from django.db.models import F, Q, Sum
from django.urls import reverse
from django.utils import timezone

from cupons.models import Cupom

from .models import EnvioEmail, ModeloEmail

log = logging.getLogger(__name__)

MAX_TENTATIVAS = 5
DATA_LOCAL = ModeloEmail.Codigo.DATA_LOCAL_DEFINIDOS
VENDA_ABERTA = ModeloEmail.Codigo.VENDA_INGRESSOS_ABERTA
MODELOS = {
    DATA_LOCAL: {
        "nome": "Data e local definidos (titulares de kit)",
        "assunto": "{evento}: data e local definidos",
        "corpo": ("Olá, {nome}.\n\nO {evento}, que o seu kit ajudou a montar, já tem data e local:\n{sessoes}\n\n"
                  "A venda de ingressos abre em breve. Avisaremos quando você puder usar os cupons do seu kit.\n"),
    },
    VENDA_ABERTA: {
        "nome": "Venda de ingressos aberta (titulares de kit)",
        "assunto": "{evento}: a venda de ingressos abriu",
        "corpo": ("Olá, {nome}.\n\nA venda de ingressos do {evento} abriu. Sessões:\n{sessoes}\n\n"
                  "Cupons do seu kit (cada uso vale 1 Inteira):\n{cupons}\n\n"
                  "Comprar com o cupom: {link}\n"),
    },
}


def _cupons_de_kit(evento):
    return Cupom.objects.filter(eventos=evento, origem=Cupom.Origem.KIT).exclude(
        situacao__in=[Cupom.Situacao.CANCELADO, Cupom.Situacao.EXPIRADO]
    )


def usos_de_cupons_disponiveis(evento):
    """Soma dos usos que restam nos cupons de kit do evento (referência para a capacidade, HU-015)."""
    total = _cupons_de_kit(evento).filter(limite_usos__isnull=False).aggregate(
        n=Sum(F("limite_usos") - F("usos_feitos"))
    )["n"]
    return max(total or 0, 0)


def cupons_de_kit_ilimitados(evento):
    """Cupons de kit sem limite de usos: aparecem à parte, sem número (HU-015)."""
    return _cupons_de_kit(evento).filter(limite_usos__isnull=True).count()


def _com_usos(cupons):
    return cupons.filter(situacao=Cupom.Situacao.ATIVO).filter(
        Q(limite_usos__isnull=True) | Q(usos_feitos__lt=F("limite_usos")))


def titulares_de_kit(evento, com_usos=False):
    from contas.models import Usuario

    cupons = _cupons_de_kit(evento)
    if com_usos:
        cupons = _com_usos(cupons)
    ids = cupons.filter(titular__isnull=False).values("titular_id")
    return Usuario.objects.filter(pk__in=ids, is_active=True).exclude(email="").order_by("pk")


def _modelo(codigo):
    modelo, _ = ModeloEmail.objects.get_or_create(codigo=codigo, defaults={**MODELOS[codigo], "sistema": True})
    return modelo


def _preencher(texto, valores):
    for chave, valor in valores.items():
        texto = texto.replace("{" + chave + "}", str(valor))
    return texto


def _linhas_sessoes(evento):
    from zoneinfo import ZoneInfo

    from eventos.models import Sessao

    fuso = ZoneInfo(evento.fuso_horario)
    sessoes = Sessao.objects.filter(evento_local__evento=evento).select_related("evento_local__local").order_by("inicio")
    return "\n".join(
        f"- {s.inicio.astimezone(fuso).strftime('%d/%m/%Y às %H:%M')} · {s.evento_local.local.nome}" for s in sessoes
    )


def _cupons_do_titular(evento, usuario):
    return list(_com_usos(_cupons_de_kit(evento)).filter(titular=usuario).order_by("pk"))


def _valores(codigo, evento, usuario):
    """Textos do e-mail, montados na hora do envio (a retomada usa os dados atuais)."""
    valores = {"nome": usuario.nome or usuario.email, "evento": evento.nome, "sessoes": _linhas_sessoes(evento)}
    if codigo == VENDA_ABERTA:
        cupons = _cupons_do_titular(evento, usuario)
        valores["cupons"] = "\n".join(
            f"- {c.codigo}: " + ("usos ilimitados" if c.limite_usos is None else
                                 f"{c.limite_usos - c.usos_feitos} uso(s) restante(s)") for c in cupons
        )
        pagina = f"{settings.SITE_URL}{reverse('pagina_evento', args=[evento.slug])}"
        valores["link"] = f"{pagina}?cupom={quote(cupons[0].codigo)}" if cupons else pagina
    return valores


def _mandar(envio, evento, usuario):
    """Uma tentativa de envio, com a linha bloqueada: dois workers não mandam o mesmo e-mail."""
    with transaction.atomic():
        envio = EnvioEmail.objects.select_for_update().select_related("modelo").get(pk=envio.pk)
        if envio.situacao == EnvioEmail.Situacao.ENVIADO:
            return False
        envio.tentativas += 1
        try:
            valores = _valores(envio.modelo.codigo, evento, usuario)
            assunto = _preencher(envio.modelo.assunto, valores)[:200]
            EmailMessage(assunto, _preencher(envio.modelo.corpo, valores), to=[envio.destinatario_email]).send()
        except Exception as erro:  # noqa: BLE001 — falha fica registrada e é retomada pela varredura
            log.warning("email_falhou envio=%s erro=%s", envio.pk, type(erro).__name__)
            envio.situacao, envio.erro = EnvioEmail.Situacao.FALHOU, f"{type(erro).__name__}: {erro}"[:2000]
        else:
            envio.situacao, envio.erro, envio.enviado_em = EnvioEmail.Situacao.ENVIADO, "", timezone.now()
            envio.assunto = assunto
        envio.save(update_fields=["situacao", "erro", "enviado_em", "tentativas", "assunto"])
    return envio.situacao == EnvioEmail.Situacao.ENVIADO


def _avisar(codigo, evento_id, usuarios):
    from eventos.models import Evento

    evento = Evento.objects.get(pk=evento_id)
    modelo = _modelo(codigo)
    enviados = 0
    for usuario in usuarios(evento):
        envio, _ = EnvioEmail.objects.get_or_create(
            chave_idempotencia=f"{codigo}:evento:{evento.pk}:usuario:{usuario.pk}",
            defaults={"modelo": modelo, "destinatario_email": usuario.email, "usuario": usuario, "evento": evento,
                      "assunto": _preencher(modelo.assunto, {"evento": evento.nome})[:200]},
        )
        enviados += _mandar(envio, evento, usuario)
    return enviados


def avisar_data_local_definidos(evento_id):
    """Manda "Data e local definidos" a cada titular de kit, uma vez. Devolve quantos saíram agora."""
    return _avisar(DATA_LOCAL, evento_id, titulares_de_kit)


def avisar_venda_ingressos_aberta(evento_id):
    """Manda "Venda de ingressos aberta" a cada titular com usos restantes, uma vez (HU-164, HU-181)."""
    return _avisar(VENDA_ABERTA, evento_id, lambda evento: titulares_de_kit(evento, com_usos=True))


def _depois_do_commit(funcao, evento_id):
    """Os e-mails saem fora da transação que os causou; se falharem aqui, a varredura retoma."""

    def _enviar():
        try:
            funcao(evento_id)
        except Exception:  # noqa: BLE001
            log.exception("aviso_falhou funcao=%s evento=%s", funcao.__name__, evento_id)

    transaction.on_commit(_enviar)


def agendar_data_local_definidos(evento_id):
    _depois_do_commit(avisar_data_local_definidos, evento_id)


def agendar_venda_ingressos_aberta(evento_id):
    _depois_do_commit(avisar_venda_ingressos_aberta, evento_id)


def retomar(agora=None):
    """Varredura do beat: avisos que falharam, ou pendentes há mais de 2 min, até MAX_TENTATIVAS."""
    agora = agora or timezone.now()
    parados = EnvioEmail.objects.filter(
        Q(situacao=EnvioEmail.Situacao.FALHOU)
        | Q(situacao=EnvioEmail.Situacao.PENDENTE, criado_em__lte=agora - timedelta(minutes=2)),
        modelo__codigo__in=list(MODELOS), tentativas__lt=MAX_TENTATIVAS,
        evento__isnull=False, usuario__isnull=False,
    ).select_related("evento", "usuario").order_by("pk")[:200]
    return sum(_mandar(envio, envio.evento, envio.usuario) for envio in list(parados))
