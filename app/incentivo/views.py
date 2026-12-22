"""Telas do incentivo à cultura: regras (HU-190), evento incentivado (HU-191) e plano por cotas (HU-192).
Funcionam sem JavaScript."""
from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from cadastros.models import TipoEntrada
from comum.cnpj import formatar as formatar_cnpj
from contas.permissoes import exige
from eventos.models import Sessao
from eventos.views import _evento, _topo_painel
from pedidos.carrinho import brl

from . import regras as rg
from . import servicos as sv
from .models import CotaIncentivo, RegraIncentivo

SITUACOES = [("ativas", "Ativas"), ("inativas", "Inativas"), ("todas", "Todas")]
LINHAS_PATROCINADOR = 5


@exige("configuracoes")
def regras(request):
    situacao = request.GET.get("situacao", "ativas")
    if situacao not in dict(SITUACOES):
        situacao = "ativas"
    return render(request, "incentivo/regras.html", {"regras": rg.listar(situacao), "situacao": situacao,
                                                      "situacoes": SITUACOES, "menu": "incentivo",
                                                      "aviso": sv.AVISO_NORMA})


@exige("configuracoes")
def regra(request, pk=None):
    obj = get_object_or_404(RegraIncentivo, pk=pk) if pk else None
    d, cotas, marcas = rg.formulario(obj)
    erros = {}
    if request.method == "POST":
        acao = request.POST.get("acao", "salvar")
        if acao in ("inativar", "ativar") and obj:
            rg.mudar_situacao(obj, acao == "ativar", request.user)
            messages.success(request, f"Regra “{obj.nome}” {'ativada' if obj.ativo else 'inativada'}.")
            return redirect("incentivo:regras")
        if acao == "publicar" and obj:
            erros = rg.publicar(obj, request.user)
            if not erros:
                obj.refresh_from_db()
                n = obj.eventos.count()
                manter = (f" {n} evento{'s' if n > 1 else ''} já marcado{'s' if n > 1 else ''} continua{'m' if n > 1 else ''} "
                          "com a versão em que foi marcado." if n else "")
                messages.success(request, f"Versão {obj.versao} da regra “{obj.nome}” publicada: vale para os próximos eventos.{manter}")
                return redirect("incentivo:regra", pk=obj.pk)
            messages.error(request, "Não foi possível publicar: " + "; ".join(erros.values()) + ". Corrija no rascunho.")
            return redirect("incentivo:regra", pk=obj.pk)
        if acao == "descartar" and obj:
            if rg.descartar(obj, request.user):
                messages.success(request, f"Rascunho descartado. A versão {obj.versao} publicada continua valendo.")
            return redirect("incentivo:regra", pk=obj.pk)
        d, cotas, marcas = rg.ler(request.POST, request.FILES)
        valores, erros = rg.validar(d, cotas, marcas, obj)
        if not erros and obj is None:
            salvo = rg.salvar(d, valores, cotas, marcas, request.user)
            messages.success(request, f"Regra “{salvo.nome}” criada e publicada (versão 1).")
            return redirect("incentivo:regra", pk=salvo.pk)
        if not erros:
            rg.guardar_rascunho(obj, d, valores, cotas, marcas, request.user)
            messages.success(request, f"Rascunho salvo. A versão {obj.versao} publicada continua valendo até você publicar. "
                                      "Confira a prévia.")
            return redirect(reverse("incentivo:regra", args=[obj.pk]) + "#previa")
    return render(request, "incentivo/regra.html", {
        "regra": obj, "d": d, "cotas": cotas, "marcas": marcas, "erros": erros, "menu": "incentivo",
        "tipos": CotaIncentivo.Tipo.choices, "limites": CotaIncentivo.Limite.choices, "aviso": sv.AVISO_NORMA,
        "meias": TipoEntrada.objects.filter(eh_meia_entrada=True, ativo=True).order_by("nome"),
        "n_eventos": obj.eventos.count() if obj else 0, "historico": rg.historico(obj) if obj else [],
        "previa": rg.previa(obj) if obj else [],
    })


def _linhas_patrocinador(inc, leitura=None):
    if leitura is not None:
        linhas = [{"nome": p["nome"], "cnpj": p["cnpj"], "valor": p["valor_txt"]} for p in leitura.patrocinadores]
    elif inc:
        linhas = [{"nome": p.nome, "cnpj": formatar_cnpj(p.cnpj) if p.cnpj else "",
                   "valor": brl(p.valor_investido).removeprefix("R$ ") if p.valor_investido else ""}
                  for p in inc.patrocinadores.all()]
    else:
        linhas = []
    linhas += [{"nome": "", "cnpj": "", "valor": ""}] * max(LINHAS_PATROCINADOR - len(linhas), 0)
    return [{**li, "n": n} for n, li in enumerate(linhas[:LINHAS_PATROCINADOR])]


@exige("eventos")
def evento(request, pk):
    """Aba Incentivo do evento: marcar, dados do projeto, sessões exclusivas, plano e exportações."""
    ev = _evento(request, pk)
    agora = timezone.now()
    inc = sv.incentivo_de(ev)
    erros, leitura, confirmar_desmarcar = {}, None, False
    dados = {"regra": str(inc.regra_id) if inc else "", "numero_projeto": inc.numero_projeto if inc else "",
             "proponente": inc.proponente if inc else ""}
    if request.method == "POST":
        acao = request.POST.get("acao", "")
        if acao == "salvar":
            leitura = sv.ler(request.POST, LINHAS_PATROCINADOR)
            dados = {k: leitura.dados[k] for k in ("regra", "numero_projeto", "proponente")}
            if leitura.ok:
                novo = inc is None
                sv.salvar(ev, leitura, request.user)
                messages.success(request, "Evento marcado como incentivado." if novo else "Dados do incentivo salvos.")
                return redirect("incentivo:evento", pk=ev.pk)
            erros = leitura.erros
        elif acao == "sessoes" and inc:
            chaves = {c["chave"] for c in inc.regra_copia["cotas"]}
            for s in Sessao.objects.filter(evento_local__evento=ev):
                valor = request.POST.get(f"sessao-{s.pk}", "")
                if valor in chaves | {""} and valor != s.cota_exclusiva:
                    s.cota_exclusiva = valor
                    s.save(update_fields=["cota_exclusiva", "atualizado_em"])
            messages.success(request, "Sessões exclusivas salvas.")
            return redirect("incentivo:evento", pk=ev.pk)
        elif acao == "desmarcar" and inc:
            if sv.tem_vendas(ev) and request.POST.get("confirmar") != "1":
                confirmar_desmarcar = True
            else:
                sv.desmarcar(ev, request.user)
                messages.success(request, "O evento não é mais incentivado. As marcas e o plano saíram.")
                return redirect("incentivo:evento", pk=ev.pk)
    if request.GET.get("exportar") in ("csv", "pdf") and inc:
        plano = sv.plano(ev)
        fuso = ev.fuso_horario
        from eventos import publicacao

        publicacao.auditar(request.user, "incentivo.plano_exportar", ev, depois={"formato": request.GET["exportar"]})
        if request.GET["exportar"] == "csv":
            resposta = HttpResponse(sv.csv_texto(plano, fuso), content_type="text/csv; charset=utf-8")
            resposta["Content-Disposition"] = f'attachment; filename="plano-de-distribuicao-{ev.slug}.csv"'
        else:
            resposta = HttpResponse(sv.pdf(plano, fuso, agora), content_type="application/pdf")
            resposta["Content-Disposition"] = f'attachment; filename="plano-de-distribuicao-{ev.slug}.pdf"'
        return resposta
    contexto = {**_topo_painel(request, ev, agora), "aba": "incentivo", "inc": inc, "dados": dados, "erros": erros,
                "regras": RegraIncentivo.objects.filter(ativo=True).order_by("nome"), "aviso": sv.AVISO_NORMA,
                "patrocinadores": _linhas_patrocinador(inc, leitura), "confirmar_desmarcar": confirmar_desmarcar}
    if inc:
        plano = sv.plano(ev)
        contexto.update(plano=plano, avisos=sv.avisos(plano, agora), sobras=sv.sobras(plano),
                        pendencias=sv.pendencias(ev), cotas=inc.regra_copia["cotas"],
                        todas_sessoes=Sessao.objects.filter(evento_local__evento=ev, ativa=True).order_by("inicio"))
    return render(request, "incentivo/evento.html", contexto)

