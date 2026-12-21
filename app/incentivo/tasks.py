from celery import shared_task


@shared_task
def avisar_prazos():
    """Avisos do prazo da prestação de contas dos eventos incentivados (HU-195)."""
    from .relatorio import avisar_prazos as avisar

    return {"enviados": avisar()}
