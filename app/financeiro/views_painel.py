"""Financeiro › Recebimentos (F01): resultado do evento, recebimentos por pedido e caixa dos kits.

Ver: Administrador, Produtor e Financeiro. CSV com CPF completo: quem pode exportar dados (HU-005).
"""
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.http import Http404, HttpResponse
from django.shortcuts import render

from comum import datas
from contas.permissoes import eventos_visiveis, exige, pode
from eventos.models import Evento
from eventos.publicacao import auditar

from . import painel as pn

ABAS = (("resultado", "Recebimentos e resultado"), ("kits", "Kits (caixa antecipado)"))
ULTIMO = "financeiro_evento"  # último evento escolhido, para voltar nele (2ª revisão de UX)


def _eventos(usuario):
    return eventos_visiveis(usuario, Evento.objects.exclude(status=Evento.Status.RASCUNHO)).order_by("-publicado_em", "-pk")


def _periodo(request, evento):
    de, ate = request.GET.get("de", "").strip(), request.GET.get("ate", "").strip()
    erros = {}
    d_de, d_ate = datas.ler_data(de) if de else None, datas.ler_data(ate) if ate else None
    if de and not d_de:
        erros["de"] = "Data inválida. Use dd/mm/aaaa."
    if ate and not d_ate:
        erros["ate"] = "Data inválida. Use dd/mm/aaaa."
    if d_de and d_ate and d_ate < d_de:
        erros["ate"] = "A data final deve ser igual ou posterior à inicial."
    # Com erro, nada de totais, lista ou CSV: antes o servidor caía em "desde a abertura" e exportava tudo,
    # e o aviso da tela se perdia quando a planilha circulava (3.4ª revisão de UX, F02).
    return pn.Periodo(d_de, d_ate, evento.fuso_horario), {"de": de, "ate": ate}, erros


def _nome_arquivo(prefixo, evento, periodo):
    """Evento e período no nome do CSV (F02): recebimentos-festival-2026-12-01-a-2026-12-31.csv."""
    if periodo.de or periodo.ate:
        de = periodo.de.isoformat() if periodo.de else "inicio"
        ate = periodo.ate.isoformat() if periodo.ate else "hoje"
        return f"{prefixo}-{evento.slug}-{de}-a-{ate}"
    return f"{prefixo}-{evento.slug}-desde-a-abertura"


def _csv(texto, nome):
    resposta = HttpResponse(texto, content_type="text/csv; charset=utf-8")
    resposta["Content-Disposition"] = f'attachment; filename="{nome}.csv"'
    return resposta


@exige("participantes")
def recebimentos(request):
    eventos = list(_eventos(request.user))
    explicito = request.GET.get("evento", "").strip()
    pedido = explicito or str(request.session.get(ULTIMO, ""))
    evento = next((e for e in eventos if str(e.pk) == pedido), None)
    if explicito and evento is None:
        # F01: um evento pedido e inexistente (ou sem acesso) não vira outro evento em silêncio.
        raise Http404("Evento não encontrado.")
    if evento is None and eventos:
        evento = pn.ultimo_pago(eventos) or eventos[0]
    if evento is not None:
        request.session[ULTIMO] = evento.pk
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
    # F01: o evento efetivo vai sempre na URL da exportação e da paginação, mesmo quando veio da sessão. Antes,
    # trocar de evento em outra aba fazia o link "?&exportar=pedidos" baixar o outro evento.
    consulta["evento"] = str(evento.pk)
    consulta["aba"] = aba
    exportar = request.GET.get("exportar")
    if exportar in ("pedidos", "kits"):
        if not contexto["pode_exportar"]:
            raise PermissionDenied
        if erros:
            return HttpResponse("Período inválido: " + " ".join(erros.values()) + " Corrija em Recebimentos e exporte de novo.",
                                status=400, content_type="text/plain; charset=utf-8")
        if exportar == "pedidos":
            linhas = pn.pedidos(evento, periodo, situacao)
            auditar(request.user, "financeiro.exportar_recebimentos", evento,
                    {"linhas": len(linhas), "periodo": periodo.texto, "situacao": situacao or "todas"})
            return _csv(pn.csv_pedidos(linhas), _nome_arquivo("recebimentos", evento, periodo))
        linhas = pn.kits_por_data(evento, periodo)
        auditar(request.user, "financeiro.exportar_kits", evento, {"linhas": len(linhas), "periodo": periodo.texto})
        return _csv(pn.csv_kits(linhas), _nome_arquivo("kits-por-data", evento, periodo))
    contexto.update({"form": form, "erros": erros, "periodo": periodo, "consulta": consulta.urlencode(),
                     "situacoes": pn.SITUACOES_FILTRO, "foco": next(iter(erros), "")})
    if erros:
        return render(request, "financeiro/recebimentos.html", contexto)
    if aba == "kits":
        contexto.update({"dias": pn.kits_por_data(evento, periodo), "publico": pn.publico_esperado(evento),
                         "r": pn.resultado(evento, periodo)})
    else:
        linhas = pn.pedidos(evento, periodo, situacao)
        pagina = Paginator(linhas, 25).get_page(request.GET.get("pagina"))
        contexto.update({"r": pn.resultado(evento, periodo), "pagina": pagina, "filtrados": pn.somar(linhas)})
        if len(eventos) > 1:
            contexto["todos"], contexto["todos_total"] = pn.consolidado(eventos, periodo.de, periodo.ate)
    return render(request, "financeiro/recebimentos.html", contexto)
