"""Financeiro › Conciliação (HU-083): conferir agora, divergências abertas e resolvidas."""
from datetime import timedelta

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from comum.datas import ler_data
from contas.clientes import pedidos_visiveis
from contas.permissoes import exige
from pagamentos.cobranca_api import obter_api

from . import conciliacao as cc
from .models import Conciliacao, Divergencia


def _visiveis(usuario):
    """Divergências dos pedidos que o membro vê; as sem pedido (Pix recebido) aparecem para todos do Financeiro."""
    return Divergencia.objects.filter(Q(pedido__isnull=True) | Q(pedido__in=pedidos_visiveis(usuario)))


@exige("financeiro")
def conciliacao(request):
    hoje = timezone.localdate()
    aba = "resolvidas" if request.GET.get("aba") == "resolvidas" else "abertas"
    form = {"de": (hoje - timedelta(days=7)).strftime("%d/%m/%Y"), "ate": (hoje - timedelta(days=1)).strftime("%d/%m/%Y")}
    erro = ""
    if request.method == "POST" and request.POST.get("acao") == "conciliar":
        form = {"de": request.POST.get("de", "").strip(), "ate": request.POST.get("ate", "").strip()}
        de, ate = ler_data(form["de"]), ler_data(form["ate"])
        if de is None or ate is None:
            erro = "Informe as datas no formato dd/mm/aaaa."
        elif ate > hoje:
            erro = "A data final não pode ser futura."
        else:
            try:
                conc = cc.conciliar(de, ate, obter_api(), request.user)
            except cc.PeriodoInvalido as e:
                erro = str(e)
            else:
                # 3.4ª revisão de UX: o resultado diz o que confere, o que difere, o que ficou sem resposta e o que segue
                # aberto ("0 novas" sozinho parecia "nada pendente").
                texto = (f"{de:%d/%m/%Y} a {ate:%d/%m/%Y}: {conc.resumo} · {conc.recebidos} Pix recebido"
                         f"{'s' if conc.recebidos != 1 else ''} · {conc.abertas} aberta{'s' if conc.abertas != 1 else ''} · "
                         f"{conc.novas} nova{'s' if conc.novas != 1 else ''}.")
                if conc.sem_resposta:
                    texto += " O banco não respondeu sobre algumas cobranças: use Consultar de novo."
                pendente = conc.erro or conc.diferencas or conc.sem_resposta
                (messages.warning if pendente else messages.success)(request, texto + (f" {conc.erro}" if conc.erro else ""))
                return redirect("financeiro:conciliacao")
    qs = _visiveis(request.user).select_related("pedido__comprador", "resolvida_por", "cobranca", "conciliacao__executada_por")
    qs = qs.filter(resolvida_em__isnull=False).order_by("-resolvida_em") if aba == "resolvidas" else qs.filter(
        resolvida_em__isnull=True).order_by("-criado_em")
    return render(request, "financeiro/conciliacao.html", {
        "form": form, "erro": erro, "aba": aba, "divergencias": qs[:200], "max_dias": cc.MAX_DIAS,
        "abertas": _visiveis(request.user).filter(resolvida_em__isnull=True).count(),
        "execucoes": Conciliacao.objects.select_related("executada_por")[:5], "menu": "conciliacao"})


@exige("financeiro")
def resolver(request, pk):
    d = get_object_or_404(_visiveis(request.user), pk=pk)
    if request.method == "POST":
        erro = cc.resolver(d, request.user, request.POST.get("nota"))
        (messages.error if erro else messages.success)(request, erro or "Divergência resolvida.")
    return redirect("financeiro:conciliacao")
