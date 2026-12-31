"""Financeiro › Chargebacks (HU-084): lista, registro pelo nº do pedido e resultado da contestação."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from contas.clientes import pedidos_visiveis
from contas.permissoes import exige
from pedidos.carrinho import brl

from . import chargebacks as cbk
from .models import Chargeback


def _visiveis(usuario):
    return Chargeback.objects.filter(pedido__in=pedidos_visiveis(usuario))


def _acao(cb, hoje):
    """O que falta fazer em cada contestação (plano de UX, E2)."""
    if cb.situacao == Chargeback.Situacao.ABERTO:
        dias = (hoje - cb.avisado_em).days
        return f"Responder ao banco e registrar o resultado · aberto há {dias} dia{'s' if dias != 1 else ''}"
    if cb.situacao == Chargeback.Situacao.GANHO:
        return "Nada a fazer: pedido, ingressos e cupons voltaram"
    return "Encerrado: os lugares bloqueados voltaram à venda"


@exige("financeiro")
def lista(request):
    filtro = request.GET.get("situacao", "aberto")
    qs = _visiveis(request.user).select_related("pedido", "registrado_por").order_by("-criado_em")
    if filtro in Chargeback.Situacao.values:
        qs = qs.filter(situacao=filtro)
    return render(request, "financeiro/chargebacks.html", {
        "linhas": [{"cb": c, "valor": brl(c.valor), "acao": _acao(c, timezone.localdate())} for c in qs[:200]], "filtro": filtro,
        "situacoes": [("aberto", "Em contestação"), ("ganho", "Ganhos"), ("perdido", "Perdidos"), ("", "Todos")],
        "menu": "chargebacks"})


@exige("financeiro")
def novo(request):
    agora = timezone.now()
    numero = (request.GET.get("pedido") or request.POST.get("pedido") or "").strip().lstrip("#")
    contexto = {"menu": "chargebacks", "numero": numero, "erro": "", "pedido": None, "d": {}, "erros": {}}
    if numero:
        pedido = (pedidos_visiveis(request.user).select_related("comprador").filter(numero=int(numero)).first()
                  if numero.isdecimal() else None)
        if pedido is None:
            contexto["erro"] = f"Pedido #{numero} não encontrado."
        elif motivo := cbk.conferir(pedido):
            contexto["erro"] = motivo
        else:
            contexto.update(pedido=pedido, total=brl(pedido.total), d={"valor": f"{pedido.total:.2f}".replace(".", ",")})
    if request.method == "POST" and contexto["pedido"]:
        d, erros = cbk.ler(request.POST, contexto["pedido"])
        contexto.update(d=d, erros=erros)
        if not erros:
            try:
                cb = cbk.registrar(contexto["pedido"], d, request.user, agora)
            except cbk.ChargebackRecusado as erro:
                contexto["erro"] = str(erro)
            else:
                messages.success(request, f"Chargeback do pedido #{cb.pedido.numero} registrado. Ingressos e cupons bloqueados.")
                return redirect("financeiro:chargeback", pk=cb.pk)
    return render(request, "financeiro/chargeback_novo.html", contexto)


@exige("financeiro")
def detalhe(request, pk):
    cb = get_object_or_404(_visiveis(request.user).select_related("pedido__comprador", "registrado_por", "decidido_por"), pk=pk)
    if request.method == "POST":
        acao, nota = request.POST.get("acao"), request.POST.get("nota", "")
        try:
            if acao == "ganho":
                cbk.ganho(cb, request.user, nota, timezone.now())
                messages.success(request, "Contestação ganha: o pedido, os ingressos e os cupons voltaram a valer.")
            elif acao == "perdido":
                cbk.perdido(cb, request.user, nota, timezone.now())
                messages.success(request, "Contestação perdida: os lugares dos ingressos bloqueados voltaram à venda.")
        except cbk.ChargebackRecusado as erro:
            messages.error(request, str(erro))
        return redirect("financeiro:chargeback", pk=cb.pk)
    b = cb.bloqueados
    return render(request, "financeiro/chargeback.html", {
        "cb": cb, "valor": brl(cb.valor), "total": brl(cb.pedido.total), "n_ingressos": len(b.get("ingressos", {})),
        "n_cupons": len(b.get("cupons", {})), "menu": "chargebacks"})
