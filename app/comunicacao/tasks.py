from celery import shared_task


@shared_task
def retomar_avisos():
    """Avisos aos titulares de kit que falharam ou ficaram pendentes (HU-015, HU-164)."""
    from .avisos import retomar

    return retomar()


@shared_task
def enviar_agendadas():
    """Comunicações automáticas dos eventos que já venceram (HU-091)."""
    from .agendadas import varrer

    return varrer()
