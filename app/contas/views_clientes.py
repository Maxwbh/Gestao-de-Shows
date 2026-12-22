"""Cadastros › Clientes e pedidos (HU-175). Administrador, Produtor e Financeiro (quem vê participantes)."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from contas.permissoes import exige, pode

from . import clientes as cl

BUSCA = "clientes_busca"  # a ficha volta para a lista com a mesma pesquisa (plano de UX, B1)


@exige("participantes")
def lista(request):
    q = request.GET.get("q", "").strip()
    request.session[BUSCA] = request.GET.urlencode()
    pagina = Paginator(cl.buscar(q, request.user), 30).get_page(request.GET.get("pagina"))
    linhas = [{"cliente": c, "contato": cl.contato(c)} for c in pagina]
    return render(request, "contas/clientes.html", {"q": q, "pagina": pagina, "linhas": linhas, "menu": "clientes"})


@exige("participantes")
def ficha(request, pk):
    cliente = get_object_or_404(cl.buscar("", request.user), pk=pk)
    revelado, erros, corrigindo, confirmar = False, {}, None, None
    if request.method == "POST":
        acao, alvo = request.POST.get("acao", ""), request.POST.get("alvo", "")
        try:
            if acao in ("reenviar-ingresso", "reenviar-cupons") and request.POST.get("confirmar") != "1":
                confirmar = cl.resumo_reenvio(cliente, request.user, acao, alvo)
            elif acao == "revelar":
                cl.revelar(cliente, request.user)
                revelado = True
            elif acao == "reenviar-ingresso":
                para = cl.reenviar_ingresso(cliente, request.user, alvo)
                messages.success(request, f"Ingresso reenviado para {para}.")
                return redirect("cadastros:cliente", cliente.pk)
            elif acao == "reenviar-cupons":
                para = cl.reenviar_cupons(cliente, request.user, alvo)
                messages.success(request, f"Cupons reenviados para {para}.")
                return redirect("cadastros:cliente", cliente.pk)
            elif acao == "corrigir-nome":
                erros = cl.corrigir_nome(cliente, request.user, alvo, request.POST.get("nome"), request.POST.get("motivo"))
                if not erros:
                    messages.success(request, "Nome do participante corrigido. O ingresso já mostra o novo nome.")
                    return redirect("cadastros:cliente", cliente.pk)
                corrigindo = {"alvo": int(alvo) if alvo.isdecimal() else None, "nome": request.POST.get("nome", ""),
                              "motivo": request.POST.get("motivo", "")}
        except cl.AcaoRecusada as erro:
            messages.error(request, str(erro))
            return redirect("cadastros:cliente", cliente.pk)
    if corrigindo is None and request.GET.get("corrigir", "").isdecimal():
        corrigindo = {"alvo": int(request.GET["corrigir"]), "nome": "", "motivo": ""}
    return render(request, "contas/cliente.html", {
        "cliente": cliente, "contato": cl.contato(cliente, revelado), "revelado": revelado,
        "pedidos": cl.ficha(cliente, request.user), "consentimentos": cl.consentimentos(cliente),
        "erros": erros, "corrigindo": corrigindo, "confirmar": confirmar,
        "volta": "?" + request.session[BUSCA] if request.session.get(BUSCA) else "",
        "pode_reembolsar": pode(request.user, "financeiro"), "menu": "clientes",
    })
