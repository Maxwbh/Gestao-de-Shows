import os

from .base import *  # noqa: F403
from .base import env

# HTTPS em tudo (requisitos não funcionais).
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 60 * 60 * 24 * 365
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_CONTENT_TYPE_NOSNIFF = True
CSRF_TRUSTED_ORIGINS = [f"https://{h}" for h in ALLOWED_HOSTS]  # noqa: F405

EMAIL_HOST = env("EMAIL_HOST", "")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = True
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "naoresponda@localhost")
EMAIL_TIMEOUT = 20
# Render grátis bloqueia SMTP: com BREVO_API_KEY o envio vai pela API HTTPS da Brevo (comum.email_brevo).
BREVO_API_KEY = env("BREVO_API_KEY", "")
if BREVO_API_KEY:
    EMAIL_BACKEND = "comum.email_brevo.BrevoBackend"
# Preload na lista dos navegadores é decisão do domínio, não do código.
SILENCED_SYSTEM_CHECKS = ["security.W021"]

# Arquivos enviados (fotos de locais, imagens de eventos, logo) ficam no volume de mídia;
# o Caddy serve só as pastas públicas (deploy/Caddyfile). Comprovantes e PDFs passam pelas views.
MEDIA_ROOT = env("DJANGO_MEDIA_ROOT", str(MEDIA_ROOT))  # noqa: F405
# O beat grava o estado num arquivo; fora da pasta do código, que é só leitura para o usuário app.
CELERY_BEAT_SCHEDULE_FILENAME = env("CELERY_BEAT_SCHEDULE_FILENAME", "/tmp/celerybeat-schedule")

# Registro de erros (decisão do usuário de 19/12/2026): Sentry, sem dados pessoais.
from comum import observabilidade  # noqa: E402

observabilidade.iniciar(
    env("SENTRY_DSN", ""),
    ambiente=env("SENTRY_AMBIENTE", AMBIENTE if AMBIENTE != "desenvolvimento" else "producao"),  # noqa: F405
    versao=env("VERSAO", os.environ.get("RENDER_GIT_COMMIT", "")[:7]),
    amostra_desempenho=float(env("SENTRY_AMOSTRA_DESEMPENHO", "0")),
)
