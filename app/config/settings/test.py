import atexit
import os
import shutil
import tempfile

os.environ.setdefault("DJANGO_SECRET_KEY", "teste")

from .base import *  # noqa: E402,F403

STORAGES["staticfiles"] = {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}  # noqa: F405
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
CELERY_TASK_ALWAYS_EAGER = True

# Imagens dos testes numa pasta temporária, apagada ao fim.
MEDIA_ROOT = tempfile.mkdtemp(prefix="gestao-media-")
atexit.register(shutil.rmtree, MEDIA_ROOT, ignore_errors=True)
