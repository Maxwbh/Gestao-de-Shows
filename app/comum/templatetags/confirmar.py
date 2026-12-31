"""Janela de confirmação padrão (mesmo modelo do gestao-contrato: título, mensagem, Cancelar e o botão da ação).

    {% load confirmar %}
    {% confirmar_acao "Excluir o modelo “Boas-vindas”?" acao="excluir" texto="Excluir modelo" cancelar=url variante="perigo" %}
      <p>O modelo some da lista; os envios feitos continuam no log.</p>
      <input type="hidden" name="alvo" value="7">
    {% endconfirmar_acao %}

O conteúdo vai no corpo da janela, dentro do formulário (campos ocultos e campos extras, como o motivo, entram ali).
O formulário envia ``confirmar=1`` e ``<nome>=<acao>`` (``nome`` é ``acao`` por padrão) por POST para ``action``
ou para a própria página. Sem JavaScript, a janela aparece no alto da página; com JavaScript, vira modal
(``alerta.js``): Esc e o × fazem o mesmo que Cancelar. ``variante`` é ``acao`` (azul) ou ``perigo`` (vermelho);
no perigo, o foco começa em Cancelar.
"""
from django import template
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe

register = template.Library()


@register.simple_block_tag(takes_context=True, end_name="endconfirmar_acao")
def confirmar_acao(context, content, titulo, acao, texto, cancelar, variante="acao", nome="acao", action="",
                   texto_cancelar="Cancelar"):
    if variante not in ("acao", "perigo"):
        raise template.TemplateSyntaxError("confirmar_acao: variante é 'acao' ou 'perigo'")
    return render_to_string("_confirmar.html", {
        "titulo": titulo, "acao": acao, "texto": texto, "cancelar": cancelar, "variante": variante, "nome": nome,
        "action": action, "texto_cancelar": texto_cancelar, "corpo": mark_safe(content.strip()),
    }, request=context.get("request"))
