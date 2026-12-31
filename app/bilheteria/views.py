"""Bilheteria: lista de sessões, venda presencial e desfazer venda (HU-085). Funciona sem JS."""
import uuid

from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from contas.permissoes import exige
from pedidos.models import Pedido

from . import servicos as sv


@exige("bilheteria")
def lista(request):
    return render(request, "bilheteria/lista.html", {"sessoes": sv.sessoes(request.user, timezone.now())})


@exige("bilheteria")
def vender(request, pk):
    agora = timezone.now()
    sessao = sv.sessao_a_venda(request.user, pk, agora)
    if sessao is None:
        raise Http404
    linhas = sv.opcoes(sessao)
    leitura = sv.Leitura()
    if request.method == "POST":
        leitura = sv.ler(request.POST, linhas)
        if not leitura.erros:
            try:
                pedido = sv.vender(sessao, leitura, request.user, agora, chave=request.POST.get("chave", ""))
            except sv.VendaRecusada as erro:
                leitura.erros["itens"] = str(erro)
            else:
                if pedido.repetida:
                    messages.info(request, f"A venda #{pedido.numero} já estava registrada: o segundo envio não criou outra venda.")
                    return redirect("bilheteria:vender", pk=sessao.pk)
                n = leitura.quantidade
                extra = f" Os ingressos vão para {leitura.email}." if leitura.email else ""
                meio = f" em {sv.MEIOS[pedido.meio_pagamento].lower()}" if pedido.meio_pagamento else ""
                messages.success(request, f"Venda #{pedido.numero} registrada: {n} ingresso{'s' if n > 1 else ''}, "
                                          f"{sv.brl(pedido.total)}{meio}. Entrada liberada.{extra}")
                return redirect("bilheteria:vender", pk=sessao.pk)
    vendas = sv.vendas(sessao, request.user)
    for p in vendas["lista"]:
        p.pode_desfazer = sv.pode_desfazer(p, request.user, agora)
    return render(request, "bilheteria/vender.html", {
        "sessao": sessao, "evento": sessao.evento_local.evento, "linhas": linhas, "d": leitura, "meios": sv.MEIOS,
        # Produto uma vez só: com um tipo de ingresso, vira o título da tabela; com vários, um título por grupo.
        "produtos": len({li["ingresso"].pk for li in linhas}),
        "vendas": vendas, "total_txt": sv.brl(leitura.total) if leitura.itens else "",
        # Uma chave por formulário: repetir o envio não registra outra venda (E4).
        "chave": sv.chave_valida(request.POST.get("chave", "")) or uuid.uuid4().hex})


@exige("bilheteria")
def desfazer(request, pk):
    agora = timezone.now()
    pedido = get_object_or_404(Pedido.objects.filter(origem=Pedido.Origem.BILHETERIA), pk=pk)
    sessao_id = pedido.itens.values_list("sessao_id", flat=True).first()
    if sv.sessao_a_venda(request.user, sessao_id, agora) is None:
        raise Http404
    if request.method == "POST":
        if not sv.pode_desfazer(pedido, request.user, agora):
            messages.error(request, "Só Administrador ou Produtor desfaz esta venda agora.")
            return redirect("bilheteria:vender", pk=sessao_id)
        try:
            sv.desfazer(pedido, request.user, request.POST.get("motivo"), agora)
        except sv.VendaRecusada as erro:
            return render(request, "bilheteria/desfazer.html", {
                "pedido": pedido, "sessao_id": sessao_id, "erro": str(erro), "motivo": request.POST.get("motivo", ""),
                "total_txt": sv.brl(pedido.total)})
        messages.success(request, f"Venda #{pedido.numero} desfeita. Devolva o valor à pessoa, se ela já pagou.")
        return redirect("bilheteria:vender", pk=sessao_id)
    return render(request, "bilheteria/desfazer.html", {"pedido": pedido, "sessao_id": sessao_id, "total_txt": sv.brl(pedido.total)})
