"""Ícone do padrão M&S (docs/aplicacao/padrao-de-icones.md): ``{% icone "nome" %}`` ou ``{% icone "nome" "icone-16" %}``.

Só aceita ícones do catálogo (configuracoes/icones.py): nome fora dele é erro, para um ícone não
aparecer numa tela sem estar no padrão. O SVG fica em templates/icones/<nome>.html, decorativo
(aria-hidden); o texto ao lado, o aria-label do botão ou o title dizem o que é.
"""
from functools import cache

from django import template
from django.template.loader import get_template
from django.utils.safestring import mark_safe

from configuracoes.icones import nomes

register = template.Library()


@cache
def _svg(nome):
    if nome not in nomes():
        raise template.TemplateSyntaxError(f"Ícone fora do padrão: {nome!r} (configuracoes/icones.py)")
    return get_template(f"icones/{nome}.html").render().strip()


@register.simple_tag
def icone(nome, classe=""):
    svg = _svg(nome)
    if classe:
        svg = svg.replace('class="icone', f'class="icone {classe}', 1)
    return mark_safe(svg)  # noqa: S308 — arquivo do próprio projeto, sem dado de usuário
