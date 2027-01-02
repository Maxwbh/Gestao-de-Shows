"""Reembolsos no painel (F02, HU-082): fila com filtros, aprovar, recusar com motivo,
concluir o cartão com comprovante, acompanhar o Pix e reembolso manual. Funciona sem JavaScript.

Ver: Administrador, Produtor e Financeiro. Decidir: Administrador e Financeiro (HU-005).
"""
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from contas.clientes import pedidos_visiveis
from contas.permissoes import exige, pode
from eventos.models import Evento
from pedidos.models import Pedido
from privacidade.models import RegistroAuditoria

from . import reembolsos as rb
from .models import Reembolso

ACOES = {"reembolso.solicitar": "Pediu o cancelamento", "reembolso.manual": "Registrou o reembolso manual",
         "reembolso.aprovar": "Aprovou", "reembolso.efetivar": "Ingressos cancelados", "reembolso.recusar": "Recusou",
         "reembolso.concluir": "Concluiu com comprovante", "reembolso.pix": "Devolução do Pix",
         "reembolso.tentar_de_novo": "Tentou de novo"}


def _decide(usuario):
    return pode(usuario, "financeiro")


def _linha(r, agora):
    pedido = r.pedido
    cobranca = next((c for c in pedido.cobrancas.all() if c.situacao == "paga"), None)
    if cobranca and cobranca.meio == "cartao":
        meio = f"Cartão {cobranca.parcelas}x" if cobranca.parcelas > 1 else "Cartão"
    elif cobranca:
        meio = "Pix Automático" if cobranca.meio == "pix_auto" else "Pix"
    else:
        meio = "—"
    prazo = rb.prazo_cdc(pedido)
    if r.origem in (Reembolso.Origem.COMPRADOR, Reembolso.Origem.MANUAL):
        cdc = (f"Dentro · até {timezone.localtime(prazo):%d/%m/%Y}" if r.dentro_do_arrependimento
               else f"Fora · comprou {timezone.localtime(pedido.confirmado_em or pedido.criado_em):%d/%m/%Y}")
    else:
        cdc = "—"
    itens = list(r.itens.all())
    eventos = sorted({(i.item.sessao.evento.nome if i.item.sessao_id else i.item.kit.evento.nome) for i in itens})
    return {"r": r, "meio": meio, "cdc": cdc, "eventos": ", ".join(eventos), "n": len(itens),
            "kit": pedido.tipo == Pedido.Tipo.KITS}


def _visiveis(usuario):
    """Reembolsos dos pedidos que o membro vê (eventos liberados, HU-005)."""
    return Reembolso.objects.filter(pedido__in=pedidos_visiveis(usuario))


@exige("participantes")
def lista(request):
    agora = timezone.now()
    filtro = request.GET.get("f", "pendentes")
    filtro = filtro if filtro in rb.FILTROS else "pendentes"
    origem, q = request.GET.get("origem", ""), request.GET.get("q", "").strip()
    evento = Evento.objects.filter(pk=request.GET.get("evento")).first() if request.GET.get("evento", "").isdecimal() else None
    fila = rb.fila(filtro, origem, q, evento).filter(pedido__in=pedidos_visiveis(request.user))
    recorte = rb.fila("todos", origem, q, evento).filter(pedido__in=pedidos_visiveis(request.user))
    pagina = Paginator(fila, 25).get_page(request.GET.get("pagina"))
    return render(request, "financeiro/reembolsos.html", {
        "menu": "reembolsos", "evento": evento, "filtro": filtro, "origem": origem, "q": q, "pagina": pagina,
        "linhas": [_linha(r, agora) for r in pagina], "contagens": rb.contagens(recorte),
        "filtros": [(k, v[0]) for k, v in rb.FILTROS.items()], "origens": Reembolso.Origem.choices,
        "decide": _decide(request.user), "filtrado": bool(origem or q),
    })


@exige("participantes")
def detalhe(request, pk):
    r = get_object_or_404(_visiveis(request.user).select_related("pedido__comprador", "solicitado_por", "decidido_por"), pk=pk)
    agora = timezone.now()
    if request.method == "POST":
        if not _decide(request.user):
            raise PermissionDenied
        acao = request.POST.get("acao")
        try:
            if acao == "aprovar":
                rb.aprovar(r, request.user, agora)
                messages.success(request, f"Reembolso do pedido #{r.pedido.numero} aprovado. "
                                          "Os ingressos foram cancelados e voltaram à venda.")
            elif acao == "recusar":
                rb.recusar(r, request.user, request.POST.get("motivo_recusa", ""), agora)
                messages.success(request, f"Reembolso do pedido #{r.pedido.numero} recusado. O comprador recebe o motivo por e-mail.")
            elif acao == "concluir":
                rb.concluir_no_banco(r, request.user, request.FILES.get("comprovante"), agora)
                messages.success(request, f"Reembolso do pedido #{r.pedido.numero} concluído com o comprovante.")
            elif acao == "atualizar":
                rb.processar_pix(r.pk)
                messages.info(request, "Situação do Pix consultada na Cobranca-API.")
            elif acao == "tentar":
                rb.tentar_de_novo(r, request.user, agora)
                messages.info(request, "Nova devolução do Pix pedida à Cobranca-API.")
            else:
                raise Http404
        except rb.ReembolsoRecusado as erro:
            messages.error(request, str(erro))
        destino = request.POST.get("voltar")
        if destino == "lista":
            return redirect("financeiro:reembolsos")
        return redirect("financeiro:reembolso", pk=r.pk)
    itens = r.itens.select_related("item__sessao__evento_local__evento", "item__sessao__evento_local__local",
                                   "item__tipo_entrada", "item__kit", "item__ingresso").order_by("item_id")
    historico = list(RegistroAuditoria.objects.filter(objeto_tipo="reembolso", objeto_id=str(r.pk))
                     .select_related("usuario").order_by("em"))
    situacoes = dict(Reembolso.Situacao.choices)
    for h in historico:
        h.rotulo = ACOES.get(h.acao, h.acao)
        h.situacao_txt = situacoes.get((h.depois or {}).get("situacao"), "")
    return render(request, "financeiro/reembolso.html", {
        "menu": "reembolsos", "r": r, "linha": _linha(r, agora), "itens": itens, "historico": historico,
        "decide": _decide(request.user), "prazo": rb.prazo_cdc(r.pedido),
    })


@exige("participantes")
def comprovante(request, pk):
    r = get_object_or_404(_visiveis(request.user), pk=pk)
    if not r.comprovante:
        raise Http404
    return FileResponse(r.comprovante.open("rb"), as_attachment=True, filename=r.comprovante.name.rsplit("/", 1)[-1])


@exige("financeiro")
def novo(request):
    """Reembolso manual: a equipe escolhe o pedido, os ingressos e o motivo."""
    agora = timezone.now()
    numero = (request.GET.get("pedido") or request.POST.get("pedido") or "").strip().lstrip("#")
    contexto = {"menu": "reembolsos", "numero": numero, "erro": "", "pedido": None, "opcoes": [], "marcados": set(), "motivo": ""}
    if numero:
        pedido = (pedidos_visiveis(request.user).select_related("comprador").filter(numero=int(numero)).first()
                  if numero.isdecimal() else None)
        if pedido is None:
            contexto["erro"] = f"Pedido #{numero} não encontrado."
        elif pedido.situacao not in rb.REEMBOLSAVEIS:
            contexto["erro"] = f"Pedido #{numero} está {pedido.get_situacao_display().lower()}: só pedidos pagos podem ser reembolsados."
        else:
            contexto.update(pedido=pedido, opcoes=rb.opcoes(pedido, agora), prazo=rb.prazo_cdc(pedido))
            contexto["total_ativo"] = sum((o.item.valor_final for o in contexto["opcoes"]), rb.Decimal("0"))
    if request.method == "POST" and contexto["pedido"]:
        ids = request.POST.getlist("item")
        contexto["marcados"] = {int(x) for x in ids if x.isdecimal()}
        contexto["motivo"] = request.POST.get("motivo", "")
        if request.POST.get("acao") in ("revisar", "voltar"):
            # 3.4ª revisão de UX: antes de registrar, a revisão diz quem perde o ingresso, quanto volta e o que resta.
            if request.POST.get("acao") == "revisar":
                try:
                    if not contexto["motivo"].strip():
                        raise rb.ReembolsoRecusado("Informe o motivo do reembolso.")
                    contexto["previa"] = rb.previa(contexto["pedido"], ids, agora)
                except rb.ReembolsoRecusado as erro:
                    contexto["erro"] = str(erro)
            return render(request, "financeiro/reembolso_novo.html", contexto)
        try:
            r = rb.manual(contexto["pedido"], ids, request.user, contexto["motivo"], agora)
            messages.success(request, f"Reembolso manual do pedido #{r.pedido.numero} registrado: {rb.brl(r.valor)}.")
            return redirect("financeiro:reembolso", pk=r.pk)
        except rb.ReembolsoRecusado as erro:
            contexto["erro"] = str(erro)
    return render(request, "financeiro/reembolso_novo.html", contexto)
