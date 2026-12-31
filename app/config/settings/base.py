"""Configuração comum a todos os ambientes. Segredos só por variável de ambiente."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent


def env(nome, padrao=None):
    valor = os.environ.get(nome, padrao)
    if valor is None:
        raise RuntimeError(f"Variável de ambiente obrigatória: {nome}")
    return valor


def env_lista(nome, padrao=""):
    return [v.strip() for v in os.environ.get(nome, padrao).split(",") if v.strip()]


SECRET_KEY = env("DJANGO_SECRET_KEY")
# Chaves Fernet dos segredos no banco (comum.cifra), separadas por vírgula; a primeira cifra.
CHAVES_CIFRA = env("DJANGO_CHAVES_CIFRA", "")
DEBUG = False
ALLOWED_HOSTS = env_lista("DJANGO_ALLOWED_HOSTS")

MODULOS = [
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
    "bilheteria",
    "comunicacao",
    "privacidade",
    "incentivo",
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # unaccent: a busca da portaria ignora acentos ("joao" acha "João", HU-059).
    "django.contrib.postgres",
    *MODULOS,
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "pedidos.contexto.carrinho",
                "contas.contexto.permissoes",
                "comum.contexto.marca",
            ],
        },
    },
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("PGDATABASE", "gestao_shows"),
        "USER": env("PGUSER", "postgres"),
        "PASSWORD": env("PGPASSWORD", ""),
        "HOST": env("PGHOST", "localhost"),
        "PORT": env("PGPORT", "5432"),
        "CONN_MAX_AGE": 60,
    }
}

# Homologação no Render + Supabase: uma DATABASE_URL (postgresql://usuario:senha@host:porta/banco) substitui
# as variáveis PG*. No pooler do Supabase em modo transação (porta 6543) não há cursor no servidor nem
# conexão reaproveitada; no modo sessão (5432) vale o mesmo CONN_MAX_AGE da VPS.
# Supabase compartilhado com outros sistemas: tudo no schema DB_SCHEMA (padrão gestao_shows), nada no public.
DB_SCHEMA = "public"
if os.environ.get("DATABASE_URL"):
    from comum.banco import config_da_url, schema_do_ambiente

    DB_SCHEMA = schema_do_ambiente(env("DB_SCHEMA", ""))
    DATABASES["default"].update(config_da_url(os.environ["DATABASE_URL"], DB_SCHEMA))

AUTH_USER_MODEL = "contas.Usuario"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "inicio"
LOGOUT_REDIRECT_URL = "inicio"
# Link de redefinição de senha vale 1 hora e é de uso único (HU-002).
PASSWORD_RESET_TIMEOUT = 60 * 60
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pt-br"
FORMAT_MODULE_PATH = ["config.formatos"]
TIME_ZONE = "America/Sao_Paulo"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

# Homologação no Render (sem disco permanente nem servidor web na frente): arquivos no Supabase Storage
# e as imagens públicas servidas pelo Django (comum.views.midia_publica). Na VPS, ficam desligados.
SUPABASE_URL = env("SUPABASE_URL", "")
SUPABASE_SERVICE_ROLE_KEY = env("SUPABASE_SERVICE_ROLE_KEY", "")
SUPABASE_STORAGE_BUCKET = env("SUPABASE_STORAGE_BUCKET", "gestao-shows")
if SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY:
    STORAGES["default"] = {"BACKEND": "comum.armazenamento.SupabaseStorage"}
MIDIA_PELO_DJANGO = env("MIDIA_PELO_DJANGO", "0") == "1"

# Celery (worker e beat)
CELERY_BROKER_URL = env("REDIS_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = None
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_ACKS_LATE = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_BEAT_SCHEDULE = {
    # Publicação agendada (HU-147). A abertura das vendas por data é calculada na hora; a tarefa
    # abaixo só registra a 1ª abertura da venda de ingressos e avisa os titulares de kit (HU-181).
    "publicar-agendados": {"task": "eventos.tasks.publicar_agendados", "schedule": 60.0},
    "abrir-vendas-agendadas": {"task": "eventos.tasks.abrir_vendas_agendadas", "schedule": 60.0},
    "realizar-eventos-passados": {"task": "eventos.tasks.realizar_passados", "schedule": 3600.0},
    # Reservas e Pix vencidos devolvem lugares e usos de cupom (HU-050, HU-053).
    "expirar-pedidos": {"task": "pedidos.tasks.expirar_vencidos", "schedule": 60.0},
    # Ingressos parados em "emitindo" ou com falha e e-mails que falharam (HU-122).
    "retomar-emissoes": {"task": "pedidos.tasks.retomar_emissoes", "schedule": 300.0},
    # Avisos aos titulares de kit que falharam ou ficaram pendentes (HU-015, HU-164).
    "retomar-avisos": {"task": "comunicacao.tasks.retomar_avisos", "schedule": 300.0},
    "resolver-pagos-apos-expirar": {"task": "pagamentos.tasks.resolver_pagos_apos_expirar", "schedule": 300.0},
    # Comunicações agendadas dos eventos: após a compra, antes e depois da sessão (HU-091).
    "enviar-comunicacoes-agendadas": {"task": "comunicacao.tasks.enviar_agendadas", "schedule": 900.0},
    "lembrar-usos-kit": {"task": "comunicacao.tasks.lembrar_usos_kit", "schedule": 3600.0},
    "lembrar-desconto-pendente": {"task": "comunicacao.tasks.lembrar_desconto_pendente", "schedule": 3600.0},
    # Devoluções de Pix em processamento (HU-082).
    "agendar-parcelas-pix-automatico": {"task": "pagamentos.tasks.agendar_parcelas_pix", "schedule": 3600.0},
    "retomar-devolucoes-pix": {"task": "financeiro.tasks.retomar_devolucoes_pix", "schedule": 300.0},
    # Prazo da prestação de contas dos eventos incentivados: avisos 15 e 5 dias antes (HU-195).
    "avisar-prazos-incentivo": {"task": "incentivo.tasks.avisar_prazos", "schedule": 3600.0},
    # Conciliação pedido × banco do dia anterior, com aviso de divergência (HU-083). Repetir não duplica.
    "conciliar-ontem": {"task": "financeiro.tasks.conciliar_ontem", "schedule": 6 * 3600.0},
}

# Endereço público, para os links dos e-mails (o worker não tem a requisição).
SITE_URL = env("SITE_URL", "http://localhost:8000").rstrip("/")

# Busca do endereço pelo CEP (HU-020): BrasilAPI e, se ela falhar, ViaCEP. Sem rede, o
# produtor digita o endereço; o cadastro nunca depende do serviço.
BRASILAPI_URL = env("BRASILAPI_URL", "https://brasilapi.com.br").rstrip("/")
VIACEP_URL = env("VIACEP_URL", "https://viacep.com.br").rstrip("/")
CEP_TIMEOUT = float(env("CEP_TIMEOUT", "4"))

# Cobranca-API do banco (HU-053, HU-121). "simulada" gera o QR sem banco: desenvolvimento,
# testes e demonstração. "on" usa o gateway real; sandbox ou produção é só a configuração
# abaixo e a credencial do banco cadastrada no gateway.
# Onde roda: "desenvolvimento", "homologacao" ou "producao". A base de teste (base_homologacao) só roda na homologação.
AMBIENTE = env("AMBIENTE", "desenvolvimento")
COBRANCA_API = env("COBRANCA_API", "simulada")
COBRANCA_API_URL = env("COBRANCA_API_URL", "")
COBRANCA_TENANT_ID = env("COBRANCA_TENANT_ID", "expressar")
COBRANCA_API_TIMEOUT = float(env("COBRANCA_API_TIMEOUT", "10"))
# Enquanto a tela da conta de recebimento (HU-007) não existe, o token bapi_ e a chave Pix vêm daqui.
COBRANCA_API_TOKEN = env("COBRANCA_API_TOKEN", "")
COBRANCA_CHAVE_PIX = env("COBRANCA_CHAVE_PIX", "")
# Segredo do HMAC dos eventos que o gateway envia (EVENT_WEBHOOK_SECRET lá; cabeçalho X-Signature).
COBRANCA_AVISO_SEGREDO = env("COBRANCA_AVISO_SEGREDO", "")

# Sessão do administrador expira em 8 h (requisitos não funcionais).
SESSION_COOKIE_AGE = 8 * 60 * 60

# Log em uma linha por evento, sem dados pessoais (CPF nunca vai para o log).
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "linha": {"format": "%(asctime)s %(levelname)s %(name)s %(message)s"},
    },
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "linha"}},
    "root": {"handlers": ["console"], "level": env("LOG_LEVEL", "INFO")},
}
