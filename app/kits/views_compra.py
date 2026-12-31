"""Telas do comprador para o kit — K04 e Meus kits (HU-163, HU-164, HU-197).

Funcionam sem JavaScript; o Pix confere a situação sozinho com HTMX e tem "Atualizar".
"""
from urllib.parse import urlencode

import segno
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from eventos import publicacao
from eventos.models import Evento
from pagamentos import pix_automatico
from pagamentos.cobranca_api import chave_simulada, obter_api, obter_api_opcional, simulacao_ligada
from pagamentos.models import ParcelaPix
from pagamentos.servicos import FalhaTemporaria, RecusaDaApi
from pedidos import compra as pc
from pedidos.models import Pedido

from . import compra
from . import servicos as sv
from .models import Kit


def _conta(usuario):
    cpf = f"CPF ***.***.{usuario.cpf[6:9]}-**" if usuario.cpf else ""
    return " · ".join(x for x in (usuario.nome, cpf, usuario.email) if x)


def comprar(request, slug, kit):
    """K04: quantidade, resumo e aceite das regras antes de pagar (HU-197)."""
    evento = get_object_or_404(Evento, slug=slug, status=Evento.Status.PUBLICADO)
    kit = get_object_or_404(Kit.objects.prefetch_related("itens"), pk=kit, evento=evento, ativo=True)
    if not request.user.is_authenticated:
        return redirect(f"{reverse('login')}?{urlencode({'next': request.get_full_path(), 'motivo': 'kit'})}")
    agora = timezone.now()
    cartao = compra.cartao(kit, agora, sv.preco_inteira(evento))
    quantidade, erro, aceite = 1, None, False
    if request.method == "POST":
        aceite = bool(request.POST.get("aceite"))
        try:
            quantidade = compra.ler_quantidade(request.POST.get("quantidade"), kit)
            if request.POST.get("acao") in ("mais", "menos"):
                quantidade = min(max(quantidade + (1 if request.POST["acao"] == "mais" else -1), 1), max(compra.limite(kit), 1))
            else:
                pedido = compra.reservar(request.user, kit, quantidade, aceite, agora)
                return redirect("pedidos:kit_pedido", numero=pedido.numero)
        except compra.CompraRecusada as e:
            erro = str(e)
    return render(request, "kits/comprar.html", {
        "evento": evento, "c": cartao, "quantidade": quantidade, "limite": compra.limite(kit), "erro": erro,
        "aceite": aceite, "resumo": compra.resumo(kit, quantidade), "conta": _conta(request.user),
        "uso": compra.uso_dos_cupons(evento, agora), "sem_data": not publicacao._sessoes(evento),
        "pix": compra.pix_disponivel(),
    })


def _pedido(request, numero):
    pedido = get_object_or_404(Pedido, numero=numero, comprador=request.user, tipo=Pedido.Tipo.KITS)
    return pc.atualizar(pedido, timezone.now(), obter_api_opcional())


def _contexto(pedido, erro_pix=None):
    cobranca = pc.cobranca_aberta(pedido)
    qr = None
    if cobranca and cobranca.pix_copia_e_cola:
        qr = segno.make(cobranca.pix_copia_e_cola, error="m").svg_inline(scale=5, title="QR Code do Pix")
    return pc.contexto_meios(pedido, "kits", compra.pix_disponivel()) | {
        "pedido": pedido, "itens": compra.itens_do_pedido(pedido), "evento": compra.evento_do_pedido(pedido),
        "cobranca": cobranca, "qr": qr, "erro_pix": erro_pix, "meio_erro": cobranca.meio if cobranca else "",
        "acao_secundaria": "cancelar", "rotulo_secundario": "Cancelar compra", "mostrar_total_pix": True,
        "texto_pix": "os cupons são gerados logo após o pagamento", "simular": simulacao_ligada(),
        "url_situacao": reverse("pedidos:kit_situacao", args=[pedido.numero]),
        "url_pagamento": reverse("pedidos:kit_pedido", args=[pedido.numero]),
        "texto_reservado": "O kit continua separado para você até o horário acima.",
        "texto_recorrencia": pix_automatico.texto(cobranca.recorrencia) if cobranca and cobranca.meio == "pix_auto"
        and hasattr(cobranca, "recorrencia") else "",
    }


@login_required
def pedido(request, numero):
    """K04: pagar o kit (Pix ou cartão pelo link do C6), aguardando pagamento, confirmado (Ver meus cupons) ou expirado (HU-163)."""
    p = _pedido(request, numero)
    agora = timezone.now()
    erro_pix, escolha = None, {}
    if request.method == "POST" and p.situacao in pc.ABERTOS:
        acao = request.POST.get("acao")
        if acao == "cancelar":
            evento = compra.evento_do_pedido(p)
            if pc.pagamentos.desistir(p.pk, obter_api_opcional()):
                messages.success(request, "Compra do kit cancelada. Nenhum valor foi cobrado.")
            return redirect(reverse("pagina_kits", args=[evento.slug]) if evento else "inicio")
        if acao in ("pix", "pagar"):
            retorno = request.build_absolute_uri(reverse("pedidos:kit_pedido", args=[numero]) + "?retorno=1")
            cobranca, erro_pix, meio = pc.pagar(p, request.POST, "kits", compra.pix_disponivel(), obter_api_opcional(), agora, retorno)
            if erro_pix in ("indisponivel", "parcelas"):
                messages.error(request, "Pagamento indisponível no momento. Tente mais tarde." if erro_pix == "indisponivel"
                               else "Escolha o número de parcelas.")
                return redirect("pedidos:kit_pedido", numero=numero)
            if erro_pix is None:
                if cobranca.meio == "cartao" and cobranca.situacao == "criada" and cobranca.link_pagamento:
                    return redirect(cobranca.link_pagamento)
                return redirect("pedidos:kit_pedido", numero=numero)
            p.refresh_from_db()
            escolha = {"meio_escolhido": meio, "meio_erro": meio, "parcelas_escolhidas": pc.numero_parcelas(request.POST)}
        if acao == "simular" and simulacao_ligada():
            pc.simular_pagamento(p, agora)
            return redirect("pedidos:kit_pedido", numero=numero)
    contexto = _contexto(p, erro_pix) | escolha
    contexto["retorno"] = bool(request.GET.get("retorno"))
    if p.situacao == Pedido.Situacao.REEMBOLSADO:
        from financeiro.reembolsos import sem_lugar

        contexto["sem_lugar"] = sem_lugar(p)
    if p.situacao == Pedido.Situacao.CONFIRMADO:
        contexto["kits"] = [k for k in compra.meus_kits(request.user, agora) if k["pedido"].pk == p.pk]
        contexto["parcelamento"] = pix_automatico.resumo(p)
    return render(request, "kits/pedido.html", contexto)


@login_required
def situacao(request, numero):
    """Fragmento do Pix consultado a cada 5 s; pago ou vencido, recarrega a tela do pedido."""
    p = _pedido(request, numero)
    if p.situacao != Pedido.Situacao.AGUARDANDO_PAGAMENTO:
        resposta = HttpResponse(status=204)
        resposta["HX-Redirect"] = reverse("pedidos:kit_pedido", args=[numero])
        return resposta
    contexto = _contexto(p)
    cartao = contexto["cobranca"] and contexto["cobranca"].meio == "cartao"
    return render(request, "pedidos/_cartao.html" if cartao else "pedidos/_pix.html", contexto)


@login_required
def meus_kits(request):
    """Meus kits: os cupons de cada kit, os usos e o atalho para usar (HU-164)."""
    agora = timezone.now()
    api = obter_api_opcional()
    for p in compra.pendentes(request.user):
        pc.atualizar(p, agora, api)
    return render(request, "kits/meus_kits.html", {
        "kits": compra.meus_kits(request.user, agora), "pendentes": compra.pendentes(request.user),
    })


@login_required
def parcela(request, pk):
    """HU-184: "Pagar parcela com Pix" para a parcela do Pix Automático em atraso."""
    p = get_object_or_404(ParcelaPix.objects.select_related("recorrencia__pedido"), pk=pk,
                          recorrencia__pedido__comprador=request.user)
    agora, erro = timezone.now(), None
    if request.method == "POST":
        if request.POST.get("acao") == "simular" and simulacao_ligada() and p.txid_avulso:
            pix_automatico.processar_aviso_parcela(chave_simulada(), p, True, p.valor, {"simulado": True}, agora)
            messages.success(request, f"Parcela {p.numero} paga. Os cupons do kit voltaram a valer.")
            return redirect("pedidos:meus_kits")
        try:
            pix_automatico.pix_da_parcela(p, obter_api(), agora)
            return redirect("pedidos:kit_parcela", pk=p.pk)
        except (RecusaDaApi, FalhaTemporaria):
            erro = "Não foi possível gerar o Pix agora. Tente de novo em instantes."
    p.refresh_from_db()
    valido = p.situacao == ParcelaPix.Situacao.EM_ATRASO and p.pix_copia_e_cola and p.pix_expira_em and p.pix_expira_em > agora
    qr = segno.make(p.pix_copia_e_cola, error="m").svg_inline(scale=5, title="QR Code do Pix") if valido else None
    return render(request, "kits/parcela.html", {
        "parcela": p, "rec": p.recorrencia, "pedido": p.recorrencia.pedido, "qr": qr, "valido": valido, "erro": erro,
        "simular": simulacao_ligada(), "valor": pix_automatico.brl(p.valor),
    })
