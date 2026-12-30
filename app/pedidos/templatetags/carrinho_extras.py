"""Filtros do carrinho."""
from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def subtotal(linhas):
    """Soma do valor atual (já com desconto) das linhas de um evento e sessão do carrinho."""
    return sum((linha.valor for linha in linhas), Decimal("0"))
