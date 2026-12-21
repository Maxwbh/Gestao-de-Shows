"""Checagens de produção do app comum."""
from django.conf import settings
from django.core.checks import Tags, Warning, register


@register(Tags.security, deploy=True)
def chaves_de_cifra(app_configs, **kwargs):
    """Sem DJANGO_CHAVES_CIFRA, o token da Cobranca-API fica preso ao SECRET_KEY (trocar um perde o outro)."""
    if getattr(settings, "CHAVES_CIFRA", ""):
        return []
    return [Warning(
        "DJANGO_CHAVES_CIFRA não definida: a cifra dos segredos no banco usa uma chave derivada do SECRET_KEY.",
        hint='Gere com: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"',
        id="comum.W001",
    )]
