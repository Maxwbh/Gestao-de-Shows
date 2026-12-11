"""GET de JSON nos serviços públicos de apoio (BrasilAPI e ViaCEP).

Tempo limite curto (``CEP_TIMEOUT``): a consulta só ajuda a preencher e nunca
segura a tela (arquitetura, seção 3.1).
"""
import json
import urllib.request

from django.conf import settings


def get_json(url):
    pedido = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "gestao-de-shows"})
    with urllib.request.urlopen(pedido, timeout=settings.CEP_TIMEOUT) as resposta:  # noqa: S310 (URL da configuração)
        return json.loads(resposta.read().decode("utf-8"))
