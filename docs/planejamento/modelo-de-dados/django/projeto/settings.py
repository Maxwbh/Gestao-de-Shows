"""Configuração mínima só para validar os modelos (check, makemigrations, sqlmigrate).

Não é a configuração da aplicação: não tem rotas, telas nem segredos.
"""
import os

SECRET_KEY = "somente-para-validar-o-modelo"
USE_TZ = True
TIME_ZONE = "America/Sao_Paulo"
LANGUAGE_CODE = "pt-br"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "contas.Usuario"

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "comum",
    "contas",
    "configuracoes",
    "cadastros",
    "eventos",
    "ingressos",
    "kits",
    "cupons",
    "pedidos",
    "pagamentos",
    "financeiro",
    "portaria",
    "comunicacao",
    "privacidade",
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("PGDATABASE", "gestao_shows"),
        "USER": os.environ.get("PGUSER", "postgres"),
        "HOST": os.environ.get("PGHOST", "localhost"),
        "PASSWORD": os.environ.get("PGPASSWORD", ""),
    }
}
