from celery import shared_task
from django.utils import timezone

from . import publicacao


@shared_task
def publicar_agendados():
    """Publica os eventos agendados cuja hora chegou (HU-147). Roda a cada minuto no beat."""
    return publicacao.publicar_agendados(timezone.now())
