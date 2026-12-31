"""Ajuda contextual padrão M&S (MS-UX01): um ícone de ajuda (circle-help) ao lado do rótulo abre uma explicação curta.

    <div class="rotulo-campo"><label for="prazo">Prazo de pagamento (min)</label>
      {% ajuda "ajuda-prazo" "Prazo de pagamento" %}Depois do prazo, o pedido expira.{% endajuda %}</div>

Abre com clique, toque, Enter ou Espaço; fecha com Escape, outro clique ou outro ⓘ. O texto fica no
HTML: o campo aponta para ele com ``aria-describedby`` e o leitor de tela o lê ao entrar no campo.
"""
from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from .icones import icone

register = template.Library()


@register.simple_block_tag(end_name="endajuda")
def ajuda(content, id_texto, rotulo):
    return format_html(
        '<button type="button" class="ajuda-botao" popovertarget="{0}" aria-controls="{0}" aria-expanded="false"'
        ' data-ajuda aria-label="Ajuda: {1}" title="Ajuda">{3}</button>'
        '<span class="ajuda-texto" id="{0}" popover role="tooltip">{2}</span>',
        id_texto, rotulo, mark_safe(content.strip()), icone("circle-help", "icone-16"),
    )
