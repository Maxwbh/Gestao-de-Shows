"""Tarefas periódicas do Pix Automático (Celery beat, HU-184)."""
from celery import shared_task


@shared_task
def agendar_parcelas_pix():
    """Agenda no banco as parcelas que vencem em até 3 dias e confere as enviadas sem aviso."""
    from .pix_automatico import agendar_parcelas

    return agendar_parcelas()
