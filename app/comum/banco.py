"""Banco por DATABASE_URL (homologação no Render com o Postgres do Supabase)."""
from urllib.parse import parse_qs, unquote, urlsplit

PORTA_POOLER_TRANSACAO = 6543


def config_da_url(url):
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
    if porta == PORTA_POOLER_TRANSACAO:
        # O pooler em modo transação troca a conexão a cada transação.
        config["CONN_MAX_AGE"] = 0
        config["DISABLE_SERVER_SIDE_CURSORS"] = True
    return config
