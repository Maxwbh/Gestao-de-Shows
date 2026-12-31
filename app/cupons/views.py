"""Cupons no painel (C01, C03, C04): lista com busca e filtros, criar e editar com todas as
regras, pausar, retomar e duplicar (HU-130 a 132, 134, 135). Funciona sem JavaScript."""
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from contas.permissoes import eventos_visiveis, exige
from eventos.models import Evento
from kits.servicos import _link as link_do_evento

from . import desempenho as dsp
from . import gestao, lotes
from .models import Cupom, LoteCupons


def _eventos(usuario):
    return eventos_visiveis(usuario, Evento.objects.exclude(status=Evento.Status.CANCELADO))


@exige("cupons_kits")
def lista(request):
    eventos = _eventos(request.user)
    q, evento, status, origem = (request.GET.get(c, "").strip() for c in ("q", "evento", "status", "origem"))
    linhas = gestao.listar(eventos, q, evento if evento.isdecimal() else "", status, origem)
    todas = linhas if not (q or status or origem) else gestao.listar(eventos, evento=evento if evento.isdecimal() else "")
    return render(request, "cupons/lista.html", {
        "linhas": linhas, "q": q, "evento": evento, "status": status, "origem": origem, "menu": "cupons",
        "eventos": eventos.order_by("nome"), "situacoes": gestao.SITUACOES, "origens": gestao.ORIGENS,
        "cortesias": gestao.resumo_cortesias(todas), "filtrado": bool(q or evento or status or origem),
        "lotes": lotes.linhas(lotes.lotes_visiveis(eventos, evento if evento.isdecimal() else "")) if not q else [],
    })


ALHEIO = "Este cupom vale também para eventos que não estão liberados para você: só quem vê todos eles pode alterá-lo."


def _de_outros_eventos(cupom, usuario):
    """Cupom que vale também em evento fora dos liberados ao membro (HU-005): só consulta."""
    return cupom.eventos.exclude(pk__in=eventos_visiveis(usuario, Evento.objects.all()).values("pk")).exists()


@exige("cupons_kits")
def cupom(request, pk=None):
    eventos = _eventos(request.user)
    existente = None
    if pk:
        existente = get_object_or_404(Cupom.objects.filter(origem=Cupom.Origem.PROMOCIONAL, eventos__in=eventos).distinct(), pk=pk)
        if existente.lote_id:
            return redirect("cupons:lote", pk=existente.lote_id)  # código de lote segue as regras do lote
    inicial = eventos.filter(pk=request.GET.get("evento")).first() if request.GET.get("evento", "").isdecimal() else None
    form, erros, leitura = gestao.formulario(existente, inicial), {}, None
    if request.method == "POST" and existente and _de_outros_eventos(existente, request.user):
        messages.error(request, ALHEIO)
        return redirect("cupons:editar", pk=existente.pk)
    if request.method == "POST":
        form = gestao.ler_post(request.POST)
        acao = request.POST.get("acao")
        if acao == "gerar":
            primeiro = eventos.filter(pk__in=[x for x in form["eventos"] if x.isdecimal()]).order_by("nome").first()
            form["codigo"] = gestao.gerar_codigo(primeiro, form["valor"] if form["tipo_desconto"] == "percentual" else "")
        leitura = gestao.validar(form, eventos, existente)
        if acao == "salvar":
            erros = leitura.erros
            if leitura.ok:
                salvo, erros = gestao.salvar(leitura, request.user, existente)
                if salvo:
                    pausado = ""
                    if form.get("ativo") is not None:  # switch Ativo: mesma regra de Pausar/Retomar
                        gestao.pausar(salvo, not form["ativo"], request.user)
                        salvo.refresh_from_db(fields=["situacao"])
                        pausado = " Ele está pausado: novos usos ficam bloqueados." if salvo.situacao == Cupom.Situacao.PAUSADO else ""
                    messages.success(request, f"Cupom {salvo.codigo} salvo: {gestao.descricao(salvo)}.{pausado}")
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
        "ativo_editavel": existente is None or existente.situacao in (Cupom.Situacao.ATIVO, Cupom.Situacao.PAUSADO),
        "faixas_abertas": any(f["quantidade"] for f in form["faixas"]) or any(k.startswith("faixa") for k in erros),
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
    if _de_outros_eventos(c, request.user):
        messages.error(request, ALHEIO)
        o_que = ""
    if o_que in ("pausar", "retomar"):
        if gestao.pausar(c, o_que == "pausar", request.user):
            messages.success(request, f"Cupom {c.codigo} pausado: novos usos estão bloqueados; pedidos já feitos seguem."
                             if o_que == "pausar" else f"Cupom {c.codigo} ativo de novo.")
    elif o_que == "duplicar" and not c.lote_id:
        copia = gestao.duplicar(c, request.user)
        messages.success(request, f"Cópia {copia.codigo} criada pausada, com as mesmas regras. Revise e ative.")
        return redirect("cupons:editar", pk=copia.pk)
    voltar = request.POST.get("voltar", "")
    return redirect(voltar if voltar.startswith("/painel/") else reverse("cupons:lista"))




@exige("cupons_kits")
def novo_lote(request):
    """Gerar cupons em massa (HU-133): prefixo, quantidade e regras; cada código vale 1 uso."""
    eventos = _eventos(request.user)
    inicial = eventos.filter(pk=request.GET.get("evento")).first() if request.GET.get("evento", "").isdecimal() else None
    form, erros = lotes.formulario(inicial), {}
    if request.method == "POST":
        form = lotes.ler_post(request.POST)
        leitura = lotes.validar(form, eventos)
        if request.POST.get("acao") == "gerar":
            erros = leitura.erros
            if leitura.ok:
                lote, erros = lotes.gerar(leitura, request.user)
                if lote:
                    pausado = " Os códigos estão pausados: retome o lote para liberar." if form.get("ativo") is False else ""
                    messages.success(request, f"{lote.quantidade} códigos gerados no lote {lote.prefixo}.{pausado} "
                                              "Baixe o CSV para distribuir.")
                    return redirect("cupons:lote", pk=lote.pk)
    else:
        leitura = lotes.validar(form, eventos)
    return render(request, "cupons/lote_novo.html", {
        "form": form, "erros": erros, "menu": "cupons", "eventos": eventos.order_by("nome"), "tipos": gestao.TIPOS,
        "vale_para": Cupom.ValePara.choices, "tipos_por_evento": gestao.tipos_por_evento(leitura.eventos),
        "resumo": lotes.resumo(leitura), "maximo": lotes.MAXIMO,
        "mais_opcoes": any(form.get(c) for c in ("valido_de", "valido_ate", "min_ingressos_pedido", "max_ingressos_pedido",
                                                  "tipos_ingresso")) or any(k.startswith(("valido", "min_", "max_")) for k in erros),
    })


@exige("cupons_kits")
def lote(request, pk):
    eventos = _eventos(request.user)
    lote_ = get_object_or_404(lotes.lotes_visiveis(eventos), pk=pk)
    if request.method == "POST":
        o_que = request.POST.get("acao")
        if o_que in ("pausar", "retomar"):
            n = lotes.pausar(lote_, o_que == "pausar", request.user)
            if n:
                messages.success(request, f"{n} códigos pausados: novos usos estão bloqueados; pedidos já feitos seguem."
                                 if o_que == "pausar" else f"{n} códigos ativos de novo.")
        return redirect("cupons:lote", pk=lote_.pk)
    if request.GET.get("exportar") == "csv":
        lotes.exportado(lote_, request.user)
        resposta = HttpResponse(lotes.csv_texto(lote_), content_type="text/csv; charset=utf-8")
        resposta["Content-Disposition"] = f'attachment; filename="cupons-{lote_.prefixo.lower()}.csv"'
        return resposta
    linha = lotes.linhas(LoteCupons.objects.filter(pk=lote_.pk))[0]
    q, status = request.GET.get("q", "").strip(), request.GET.get("status", "")
    codigos = lote_.cupons.order_by("codigo")
    if q:
        codigos = codigos.filter(codigo_normalizado__contains=q.upper())
    if status == "usado":
        codigos = codigos.filter(usos_feitos__gt=0)
    elif status == "disponivel":
        codigos = codigos.filter(usos_feitos=0, situacao=Cupom.Situacao.ATIVO)
    elif status == "pausado":
        codigos = codigos.filter(usos_feitos=0, situacao=Cupom.Situacao.PAUSADO)
    pagina = Paginator(codigos, 25).get_page(request.GET.get("pagina"))
    situacoes = {c.pk: gestao.situacao(c) for c in pagina}
    return render(request, "cupons/lote.html", {
        "lote": lote_, "li": linha, "menu": "cupons", "pagina": pagina, "q": q, "status": status,
        "codigos": [(c, lotes.ROTULOS_CSV[situacoes[c.pk]], situacoes[c.pk]) for c in pagina],
        "rotulo": gestao.ROTULOS[linha["situacao"]],
        "links": [(e, link_do_evento(e)) for e in linha["exemplo"].eventos.filter(status=Evento.Status.PUBLICADO)],
    })


@exige("cupons_kits")
def desempenho(request):
    """Desempenho por cupom (HU-137): usos pagos, ingressos, receita e desconto; CSV com os mesmos números."""
    from django.utils import timezone

    eventos = _eventos(request.user)
    evento, origem, ordem = (request.GET.get(c, "").strip() for c in ("evento", "origem", "ordem"))
    linhas = dsp.linhas(eventos, evento if evento.isdecimal() else "", origem, ordem or "receita")
    if request.GET.get("exportar") == "csv":
        resposta = HttpResponse(dsp.csv_texto(linhas), content_type="text/csv; charset=utf-8")
        resposta["Content-Disposition"] = 'attachment; filename="desempenho-dos-cupons.csv"'
        return resposta
    exportar = request.GET.copy()
    exportar["exportar"] = "csv"
    return render(request, "cupons/desempenho.html", {
        "linhas": linhas, "totais": dsp.totais(linhas), "evento": evento, "origem": origem, "ordem": ordem or "receita",
        "eventos": eventos.order_by("nome"), "origens": dsp.ORIGENS, "ordens": dsp.ORDENS, "menu": "cupons",
        "exportar": exportar.urlencode(), "agora": timezone.localtime(),
    })
