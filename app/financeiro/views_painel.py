"""Financeiro › Recebimentos (F01): resultado do evento, recebimentos por pedido e caixa dos kits.

Ver: Administrador, Produtor e Financeiro. CSV com CPF completo: quem pode exportar dados (HU-005).
"""
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import render

from comum import datas
from contas.permissoes import eventos_visiveis, exige, pode
from eventos.models import Evento
from eventos.publicacao import auditar

from . import painel as pn

ABAS = (("resultado", "Recebimentos e resultado"), ("kits", "Kits (caixa antecipado)"))


def _eventos(usuario):
    return eventos_visiveis(usuario, Evento.objects.exclude(status=Evento.Status.RASCUNHO)).order_by("-publicado_em", "-pk")


def _periodo(request, evento):
    de, ate = request.GET.get("de", "").strip(), request.GET.get("ate", "").strip()
    erros = {}
    d_de, d_ate = datas.ler_data(de) if de else None, datas.ler_data(ate) if ate else None
    if de and not d_de:
        erros["de"] = "Use dd/mm/aaaa."
    if ate and not d_ate:
        erros["ate"] = "Use dd/mm/aaaa."
    if d_de and d_ate and d_ate < d_de:
        erros["ate"] = "A data final vem depois da inicial."
        d_ate = None
    return pn.Periodo(d_de, d_ate, evento.fuso_horario), {"de": de, "ate": ate}, erros


def _csv(texto, nome):
    resposta = HttpResponse(texto, content_type="text/csv; charset=utf-8")
    resposta["Content-Disposition"] = f'attachment; filename="{nome}.csv"'
    return resposta


@exige("participantes")
def recebimentos(request):
    eventos = list(_eventos(request.user))
    pedido = request.GET.get("evento", "")
    evento = next((e for e in eventos if str(e.pk) == pedido), eventos[0] if eventos else None)
    aba = request.GET.get("aba") if request.GET.get("aba") in dict(ABAS) else "resultado"
    contexto = {"menu": "recebimentos", "eventos": eventos, "evento": evento, "abas": ABAS, "aba": aba,
                "pode_exportar": pode(request.user, "exportar_dados")}
    if evento is None:
        return render(request, "financeiro/recebimentos.html", contexto)
    periodo, form, erros = _periodo(request, evento)
    situacao = request.GET.get("situacao", "")
    situacao = situacao if situacao in pn.SITUACOES_FILTRO else ""
    form["situacao"] = situacao
    consulta = request.GET.copy()
    for chave in ("pagina", "exportar"):
        consulta.pop(chave, None)
    exportar = request.GET.get("exportar")
    if exportar in ("pedidos", "kits"):
        if not contexto["pode_exportar"]:
            raise PermissionDenied
        if exportar == "pedidos":
            linhas = pn.pedidos(evento, periodo, situacao)
            auditar(request.user, "financeiro.exportar_recebimentos", evento,
                    {"linhas": len(linhas), "periodo": periodo.texto, "situacao": situacao or "todas"})
            return _csv(pn.csv_pedidos(linhas), f"recebimentos-{evento.slug}")
        linhas = pn.kits_por_data(evento, periodo)
        auditar(request.user, "financeiro.exportar_kits", evento, {"linhas": len(linhas), "periodo": periodo.texto})
        return _csv(pn.csv_kits(linhas), f"kits-por-data-{evento.slug}")
    contexto.update({"form": form, "erros": erros, "periodo": periodo, "consulta": consulta.urlencode(),
                     "situacoes": pn.SITUACOES_FILTRO})
    if aba == "kits":
        contexto.update({"dias": pn.kits_por_data(evento, periodo), "publico": pn.publico_esperado(evento),
                         "r": pn.resultado(evento, periodo)})
    else:
        pagina = Paginator(pn.pedidos(evento, periodo, situacao), 25).get_page(request.GET.get("pagina"))
        contexto.update({"r": pn.resultado(evento, periodo), "pagina": pagina})
    return render(request, "financeiro/recebimentos.html", contexto)
