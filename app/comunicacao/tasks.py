from celery import shared_task


@shared_task
def retomar_avisos():
    """Avisos aos titulares de kit que falharam ou ficaram pendentes (HU-015, HU-164)."""
    from .avisos import retomar

    return retomar()
