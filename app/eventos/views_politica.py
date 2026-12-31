"""Política do evento no painel (HU-019): usar a padrão da produtora ou um texto próprio com versões."""
from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from cadastros import textos
from cadastros.models import TextoLegal
from configuracoes.views_venda import contexto_editor, tratar_editor
from contas.permissoes import exige

from .views import _evento, _topo_painel

POLITICA = TextoLegal.POLITICA_EVENTO


@exige("eventos")
def politica(request, pk):
    evento = _evento(request, pk)
    volta = reverse("eventos:politica", args=[evento.pk])
    extra = {}
    if request.method == "POST":
        acao = request.POST.get("acao", "")
        if acao in ("usar-padrao", "usar-propria"):
            try:
                textos.usar_padrao(evento, acao == "usar-padrao", request.user)
                messages.success(request, "O evento usa a política padrão da produtora." if acao == "usar-padrao"
                                 else "O evento usa a política própria.")
            except textos.TextoRecusado as erro:
                messages.error(request, str(erro))
            return redirect(volta)
        resposta, extra = tratar_editor(request, POLITICA, evento, volta)
        if resposta:
            return resposta
    topo = _topo_painel(request, evento, timezone.now())
    topo.pop("sessoes")
    return render(request, "eventos/politica.html", {
        **topo, **contexto_editor(request, POLITICA, evento, extra), "padrao": textos.vigente(POLITICA), "volta": volta,
    })
