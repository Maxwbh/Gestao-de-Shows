"""Cifra em repouso dos segredos guardados no banco (token ``bapi_`` da Cobranca-API).

Fernet (AES-128-CBC + HMAC-SHA256) da biblioteca ``cryptography``. As chaves vêm de
``DJANGO_CHAVES_CIFRA``, separadas por vírgula: a primeira cifra, todas decifram, o
que permite trocar a chave sem perder o que já está gravado (``recifrar_segredos``).
Sem a variável (desenvolvimento e testes), a chave é derivada do ``SECRET_KEY``; em
produção a checagem ``comum.W001`` avisa.

Gerar uma chave:  python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
"""
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken, MultiFernet
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

PREFIXO = "fernet:"


def chaves():
    lidas = [c.strip() for c in (getattr(settings, "CHAVES_CIFRA", "") or "").split(",") if c.strip()]
    if lidas:
        return lidas
    derivada = hashlib.sha256(f"cifra:{settings.SECRET_KEY}".encode()).digest()
    return [base64.urlsafe_b64encode(derivada).decode()]


def _fernet():
    try:
        return MultiFernet([Fernet(c) for c in chaves()])
    except ValueError as erro:
        raise ImproperlyConfigured("DJANGO_CHAVES_CIFRA: cada chave precisa ser uma chave Fernet (32 bytes em base64)") from erro


def cifrado(texto):
    return bool(texto) and texto.startswith(PREFIXO)


def cifrar(texto):
    if not texto or cifrado(texto):
        return texto
    return PREFIXO + _fernet().encrypt(texto.encode()).decode()


def decifrar(texto):
    """Texto sem o prefixo é legado (gravado antes da cifra) e volta como está."""
    if not cifrado(texto):
        return texto
    try:
        return _fernet().decrypt(texto.removeprefix(PREFIXO).encode()).decode()
    except InvalidToken:
        raise ImproperlyConfigured(
            "Não foi possível decifrar um segredo do banco: confira DJANGO_CHAVES_CIFRA (a chave usada para gravar "
            "precisa estar na lista)") from None

