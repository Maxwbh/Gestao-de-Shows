import os

os.environ.setdefault("DJANGO_SECRET_KEY", "dev-nao-usar-em-producao")
os.environ.setdefault("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

from .base import *  # noqa: E402,F403

DEBUG = True
STORAGES["staticfiles"] = {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}  # noqa: F405
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
# Sem Redis (demonstração local): CELERY_EAGER=1 roda as tarefas na hora, no próprio processo.
CELERY_TASK_ALWAYS_EAGER = os.environ.get("CELERY_EAGER") == "1"
