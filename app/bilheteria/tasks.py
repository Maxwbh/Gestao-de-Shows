"""Envio dos ingressos da bilheteria ao e-mail informado (HU-085)."""
from celery import shared_task


@shared_task
def enviar_ingressos(pedido_id):
    from .servicos import enviar

    return enviar(pedido_id)
