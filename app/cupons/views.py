"""Cupons no painel (C01, C03, C04): lista com busca e filtros, criar e editar com todas as
regras, pausar, retomar e duplicar (HU-130 a 132, 134, 135). Funciona sem JavaScript."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from contas.permissoes import eventos_visiveis, exige
from eventos.models import Evento
from kits.servicos import _link as link_do_evento

from . import gestao
from .models import Cupom


def _eventos(usuario):
    return eventos_visiveis(usuario, Evento.objects.exclude(status=Evento.Status.CANCELADO))


@exige("cupons_kits")
def lista(request):
    eventos = _eventos(request.user)
    q, evento, status, origem = (request.GET.get(c, "").strip() for c in ("q", "evento", "status", "origem"))
    linhas = gestao.listar(eventos, q, evento if evento.isdigit() else "", status, origem)
    todas = linhas if not (q or status or origem) else gestao.listar(eventos, evento=evento if evento.isdigit() else "")
    return render(request, "cupons/lista.html", {
        "linhas": linhas, "q": q, "evento": evento, "status": status, "origem": origem, "menu": "cupons",
        "eventos": eventos.order_by("nome"), "situacoes": gestao.SITUACOES, "origens": gestao.ORIGENS,
        "cortesias": gestao.resumo_cortesias(todas), "filtrado": bool(q or evento or status or origem),
    })


@exige("cupons_kits")
def cupom(request, pk=None):
    eventos = _eventos(request.user)
    existente = None
    if pk:
        existente = get_object_or_404(Cupom.objects.filter(origem=Cupom.Origem.PROMOCIONAL, eventos__in=eventos).distinct(), pk=pk)
    inicial = eventos.filter(pk=request.GET.get("evento")).first() if request.GET.get("evento", "").isdigit() else None
    form, erros, leitura = gestao.formulario(existente, inicial), {}, None
    if request.method == "POST":
        form = gestao.ler_post(request.POST)
        acao = request.POST.get("acao")
        if acao == "gerar":
            primeiro = eventos.filter(pk__in=[x for x in form["eventos"] if x.isdigit()]).order_by("nome").first()
            form["codigo"] = gestao.gerar_codigo(primeiro, form["valor"] if form["tipo_desconto"] == "percentual" else "")
        leitura = gestao.validar(form, eventos, existente)
        if acao == "salvar":
            erros = leitura.erros
            if leitura.ok:
                salvo, erros = gestao.salvar(leitura, request.user, existente)
                if salvo:
                    messages.success(request, f"Cupom {salvo.codigo} salvo: {gestao.descricao(salvo)}.")
                    return redirect("cupons:editar", pk=salvo.pk)
    else:
        leitura = gestao.validar(form | {"confirmar": True}, eventos, existente)
    escolhidos = leitura.eventos if leitura else []
    links = [(e, link_do_evento(e, existente.codigo)) for e in existente.eventos.filter(status=Evento.Status.PUBLICADO)] \
        if existente else []
    return render(request, "cupons/form.html", {
        "form": form, "erros": erros, "existente": existente, "menu": "cupons", "eventos": eventos.order_by("nome"),
        "tipos": gestao.TIPOS, "tipos_faixa": gestao.TIPOS_FAIXA, "vale_para": Cupom.ValePara.choices,
        "tipos_por_evento": gestao.tipos_por_evento(escolhidos), "resumo": gestao.resumo(leitura.dados, escolhidos, leitura.tipos),
        "pede_confirmacao": "confirmar_desconto" in erros, "faixas_travadas": bool(existente and existente.usos_feitos),
        "situacao": gestao.ROTULOS[gestao.situacao(existente)] if existente else "",
        "situacao_chave": gestao.situacao(existente) if existente else "", "links": links,
        "mais_opcoes": any(form.get(c) for c in ("valido_de", "valido_ate", "limite_usos", "usos_por_cpf",
                                                  "min_ingressos_pedido", "max_ingressos_pedido", "tipos_ingresso"))
        or any(f["quantidade"] for f in form["faixas"]) or any(k.startswith(("valido", "limite", "usos", "min_", "max_", "faixa"))
                                                              for k in erros),
    })


@exige("cupons_kits")
@require_POST
def acao(request, pk):
    c = get_object_or_404(Cupom.objects.filter(origem=Cupom.Origem.PROMOCIONAL, eventos__in=_eventos(request.user)).distinct(), pk=pk)
    o_que = request.POST.get("acao")
    if o_que in ("pausar", "retomar"):
        if gestao.pausar(c, o_que == "pausar", request.user):
            messages.success(request, f"Cupom {c.codigo} pausado: novos usos estão bloqueados; pedidos já feitos seguem."
                             if o_que == "pausar" else f"Cupom {c.codigo} ativo de novo.")
    elif o_que == "duplicar":
        copia = gestao.duplicar(c, request.user)
        messages.success(request, f"Cópia {copia.codigo} criada pausada, com as mesmas regras. Revise e ative.")
        return redirect("cupons:editar", pk=copia.pk)
    voltar = request.POST.get("voltar", "")
    return redirect(voltar if voltar.startswith("/painel/") else reverse("cupons:lista"))


