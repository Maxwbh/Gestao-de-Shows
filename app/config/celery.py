"""Worker assíncrono (Celery + Redis), decisão do usuário de 09/12/2026.

Tarefas do marco 1: emissão e e-mail depois do commit (transaction.on_commit),
expiração de reservas e pagamentos vencidos, abertura e fechamento das vendas
por data (Celery beat).
"""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

app = Celery("gestao_shows")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
