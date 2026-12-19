from django import template

from financeiro.painel import brl as _brl

register = template.Library()


@register.filter
def brl(valor):
    """R$ 1.234,56."""
    return _brl(valor or 0)
