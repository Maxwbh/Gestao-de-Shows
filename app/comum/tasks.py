from celery import shared_task


@shared_task
def ping():
    """Confere se o worker está recebendo tarefas (`celery -A config call comum.tasks.ping`)."""
    return "pong"
