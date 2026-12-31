"""Registro de erros em produção (Sentry), sem dados pessoais.

Liga só quando ``SENTRY_DSN`` está definido. Nada que identifique o comprador sai do servidor:
sem usuário, cookies, cabeçalhos, corpo das requisições, parâmetros da URL (a busca de clientes
usa e-mail e CPF), variáveis locais das pilhas e valores das consultas ao banco.
"""

DESLIGADO = {"mode": "off"}

COLETA = {
    "user_info": False,
    "cookies": DESLIGADO,
    "http_headers": {"request": DESLIGADO},
    "http_bodies": [],
    "url_query_params": DESLIGADO,
    "stack_frame_variables": False,
    "database_query_data": False,
    "queues": False,
}


def opcoes(dsn, ambiente="producao", versao="", amostra_desempenho=0.0):
    """Argumentos de ``sentry_sdk.init``; separados para o teste conferir a privacidade."""
    return {
        "dsn": dsn,
        "environment": ambiente,
        "release": versao or None,
        "traces_sample_rate": amostra_desempenho,
        "data_collection": COLETA,
        "max_request_body_size": "never",
    }


def iniciar(dsn, **kwargs):
    """Inicia o Sentry (Django e Celery são detectados sozinhos). Sem DSN, não faz nada."""
    if not dsn:
        return False
    import sentry_sdk

    sentry_sdk.init(**opcoes(dsn, **kwargs))
    return True
