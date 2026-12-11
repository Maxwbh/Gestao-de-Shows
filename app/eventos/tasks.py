from celery import shared_task
from django.utils import timezone

from . import publicacao


@shared_task
def publicar_agendados():
    """Publica os eventos agendados cuja hora chegou (HU-147). Roda a cada minuto no beat."""
    return publicacao.publicar_agendados(timezone.now())


@shared_task
def abrir_vendas_agendadas():
    """Registra a 1ª abertura das vendas de ingressos por data e avisa os titulares de kit (HU-181)."""
    return publicacao.abrir_vendas_agendadas(timezone.now())
