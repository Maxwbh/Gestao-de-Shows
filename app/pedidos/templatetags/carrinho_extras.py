"""Filtros do carrinho."""
from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def subtotal(linhas):
    """Soma do valor atual (já com desconto) das linhas de um evento e sessão do carrinho."""
    return sum((linha.valor for linha in linhas), Decimal("0"))


@register.filter
def varios_tipos(evento):
    """O evento tem mais de um tipo de ingresso ativo? Com um só, o nome dele ("Ingresso do espetáculo") não
    diz nada na compra e fica de fora (pedido do usuário, 30/12/2026)."""
    if not hasattr(evento, "_varios_tipos"):
        from ingressos.models import TipoIngresso

        evento._varios_tipos = TipoIngresso.objects.filter(evento=evento, ativo=True).count() > 1
    return evento._varios_tipos
