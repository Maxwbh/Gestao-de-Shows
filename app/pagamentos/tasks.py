"""Tarefas periódicas de pagamento (Celery beat): Pix pago depois do prazo e Pix Automático (HU-184)."""
from celery import shared_task


@shared_task
def resolver_pagos_apos_expirar():
    """Pix pago depois do prazo ainda não resolvido: refaz a reserva ou devolve o valor."""
    from .servicos import resolver_pendentes

    return resolver_pendentes()


@shared_task
def agendar_parcelas_pix():
    """Agenda no banco as parcelas que vencem em até 3 dias e confere as enviadas sem aviso."""
    from .pix_automatico import agendar_parcelas

    return agendar_parcelas()
