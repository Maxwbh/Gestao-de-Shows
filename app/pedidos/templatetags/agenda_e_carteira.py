"""Botões de agenda (HU-045) e de carteira (HU-064) nas telas do ingresso, de Meus ingressos e do evento."""
from urllib.parse import quote

from django import template
from django.urls import reverse

from pedidos import agenda, carteira

register = template.Library()


@register.simple_tag
def agenda_links(sessao):
    return agenda.links(sessao)


@register.simple_tag(takes_context=True)
def carteira_botoes(context, ingresso, chave=""):
    """{"google": link ou "", "apple": link ou ""}; a configuração é lida uma vez por página."""
    if "carteira_cfg" not in context.render_context:
        context.render_context["carteira_cfg"] = carteira.config()
    cfg = context.render_context["carteira_cfg"]
    pode = carteira.disponivel(ingresso, cfg)
    apple = reverse("pedidos:ingresso_carteira", args=[ingresso.codigo_curto]) + (f"?a={quote(chave)}" if chave else "")
    return {"google": carteira.link_google(ingresso, cfg) if pode["google"] else "", "apple": apple if pode["apple"] else ""}
