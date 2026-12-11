"""Avisos aos titulares de kit de um evento (HU-015, EP14).

O kit financia a produção antes de o evento ter data e local. Quando a 1ª sessão é
cadastrada com o evento publicado, cada titular de cupom de kit recebe uma vez o
e-mail "Data e local definidos". Cada envio fica em ``EnvioEmail`` com chave de
idempotência; quem já recebeu não recebe de novo.
"""
import logging

from django.core.mail import EmailMessage
from django.db import transaction
from django.db.models import F, Sum
from django.utils import timezone

from cupons.models import Cupom

from .models import EnvioEmail, ModeloEmail

log = logging.getLogger(__name__)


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


def titulares_de_kit(evento):
    from contas.models import Usuario

    ids = _cupons_de_kit(evento).filter(titular__isnull=False).values("titular_id")
    return Usuario.objects.filter(pk__in=ids, is_active=True).exclude(email="").order_by("pk")


def _modelo():
    modelo, _ = ModeloEmail.objects.get_or_create(
        codigo=ModeloEmail.Codigo.DATA_LOCAL_DEFINIDOS,
        defaults={
            "nome": "Data e local definidos (titulares de kit)",
            "assunto": "{evento}: data e local definidos",
            "corpo": ("Olá, {nome}.\n\nO {evento}, que o seu kit ajudou a montar, já tem data e local:\n{sessoes}\n\n"
                      "A venda de ingressos abre em breve. Avisaremos quando você puder usar os cupons do seu kit.\n"),
            "sistema": True,
        },
    )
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


def avisar_data_local_definidos(evento_id):
    """Manda o e-mail a cada titular de kit, uma vez. Devolve quantos foram enviados agora."""
    from eventos.models import Evento

    evento = Evento.objects.get(pk=evento_id)
    modelo = _modelo()
    sessoes = _linhas_sessoes(evento)
    enviados = 0
    for usuario in titulares_de_kit(evento):
        valores = {"nome": usuario.nome or usuario.email, "evento": evento.nome, "sessoes": sessoes}
        assunto = _preencher(modelo.assunto, valores)[:200]
        envio, _ = EnvioEmail.objects.get_or_create(
            chave_idempotencia=f"data_local_definidos:evento:{evento.pk}:usuario:{usuario.pk}",
            defaults={"modelo": modelo, "destinatario_email": usuario.email, "usuario": usuario, "evento": evento,
                      "assunto": assunto},
        )
        with transaction.atomic():
            envio = EnvioEmail.objects.select_for_update().get(pk=envio.pk)
            if envio.situacao == EnvioEmail.Situacao.ENVIADO:
                continue
            envio.tentativas += 1
            try:
                EmailMessage(assunto, _preencher(modelo.corpo, valores), to=[envio.destinatario_email]).send()
            except Exception as erro:  # noqa: BLE001 — falha fica registrada no log de envios
                log.warning("email_falhou envio=%s erro=%s", envio.pk, type(erro).__name__)
                envio.situacao, envio.erro = EnvioEmail.Situacao.FALHOU, f"{type(erro).__name__}: {erro}"[:2000]
            else:
                envio.situacao, envio.erro, envio.enviado_em = EnvioEmail.Situacao.ENVIADO, "", timezone.now()
                enviados += 1
            envio.save(update_fields=["situacao", "erro", "enviado_em", "tentativas"])
    return enviados


def agendar_data_local_definidos(evento_id):
    """Depois do commit: os e-mails saem fora da transação que gravou as sessões."""

    def _enviar():
        try:
            avisar_data_local_definidos(evento_id)
        except Exception:  # noqa: BLE001
            log.exception("aviso_data_local_falhou evento=%s", evento_id)

    transaction.on_commit(_enviar)
