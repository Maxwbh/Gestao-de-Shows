"""Banco por DATABASE_URL (homologação no Render com o Postgres do Supabase).

Schema isolado: o projeto do Supabase é compartilhado com outros sistemas (cada um no seu schema, como
gestao_contrato, lista_presentes e boleto_api). Este sistema usa só o schema gestao_shows: o search_path vai
no início de cada conexão e é repetido logo depois de abri-la, e nada é criado no public.
"""
import re
from urllib.parse import parse_qs, unquote, urlsplit

PORTA_POOLER_TRANSACAO = 6543
SCHEMA_PADRAO = "gestao_shows"
# Schema onde o Supabase instala as extensões (unaccent da busca da portaria). Não tem tabela de sistema.
SCHEMA_EXTENSOES = "extensions"
NOME_VALIDO = re.compile(r"^[a-z_][a-z0-9_]{0,62}$")


def schema_do_ambiente(valor):
    """DB_SCHEMA da variável de ambiente; vazio usa gestao_shows. "public" desliga o isolamento (projeto só deste sistema)."""
    nome = (valor or SCHEMA_PADRAO).strip()
    if not NOME_VALIDO.match(nome):
        raise ValueError("DB_SCHEMA inválido: use letras minúsculas, números e _ (ex.: gestao_shows).")
    return nome


def search_path(schema):
    return f"{schema},{SCHEMA_EXTENSOES}"


def config_da_url(url, schema="public"):
    """Converte postgresql://usuario:senha@host:porta/banco?sslmode=require nas chaves do DATABASES."""
    partes = urlsplit(url)
    if partes.scheme not in ("postgres", "postgresql"):
        raise ValueError("DATABASE_URL precisa começar com postgresql://")
    porta = partes.port or 5432
    opcoes = {chave: valores[-1] for chave, valores in parse_qs(partes.query).items()}
    # O Supabase só aceita conexão cifrada de fora; sem sslmode na URL, exige.
    opcoes.setdefault("sslmode", "require")
    config = {
        "NAME": unquote(partes.path.lstrip("/")) or "postgres",
        "USER": unquote(partes.username or ""),
        "PASSWORD": unquote(partes.password or ""),
        "HOST": partes.hostname or "",
        "PORT": str(porta),
        "OPTIONS": opcoes,
    }
    if schema != "public":
        if porta == PORTA_POOLER_TRANSACAO:
            # No modo transação cada comando pode ir para outra conexão do pooler, sem o search_path:
            # as tabelas iriam para o schema de outro sistema. Só o modo sessão garante o isolamento.
            raise ValueError("Schema isolado exige o pooler em modo sessão (porta 5432), não o de transação (6543).")
        if "options" in opcoes:
            raise ValueError("Tire o parâmetro options da DATABASE_URL: o search_path vem de DB_SCHEMA.")
        opcoes["options"] = f"-c search_path={search_path(schema)}"
    if porta == PORTA_POOLER_TRANSACAO:
        # O pooler em modo transação troca a conexão a cada transação.
        config["CONN_MAX_AGE"] = 0
        config["DISABLE_SERVER_SIDE_CURSORS"] = True
    return config


def fixar_search_path(sender, connection, **kwargs):
    """Repete o search_path logo ao abrir a conexão (2ª garantia, como nos outros sistemas do mesmo Supabase)."""
    from django.conf import settings

    schema = getattr(settings, "DB_SCHEMA", "public")
    if connection.vendor == "postgresql" and schema != "public":
        with connection.cursor() as c:
            c.execute(f"SET search_path TO {search_path(schema)}")
