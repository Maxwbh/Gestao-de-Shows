"""Telas do comprador para o kit — K04 e Meus kits (HU-163, HU-164, HU-168).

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
from pagamentos.cobranca_api import obter_api, simulacao_ligada
from pedidos import compra as pc
from pedidos.models import Pedido

from . import compra
from . import servicos as sv
from .models import Kit


def _conta(usuario):
    cpf = f"CPF ***.***.{usuario.cpf[6:9]}-**" if usuario.cpf else ""
    return " · ".join(x for x in (usuario.nome, cpf, usuario.email) if x)


def comprar(request, slug, kit):
    """K04: quantidade, resumo e aceite das regras antes de pagar (HU-168)."""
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
    return pc.atualizar(pedido, timezone.now(), obter_api())


def _contexto(pedido, erro_pix=None):
    cobranca = pc.cobranca_aberta(pedido)
    qr = None
    if cobranca and cobranca.pix_copia_e_cola:
        qr = segno.make(cobranca.pix_copia_e_cola, error="m").svg_inline(scale=5, title="QR Code do Pix")
    return {
        "pedido": pedido, "itens": compra.itens_do_pedido(pedido), "evento": compra.evento_do_pedido(pedido),
        "cobranca": cobranca, "qr": qr, "erro_pix": erro_pix, "pix_disponivel": compra.pix_disponivel(),
        "simular": simulacao_ligada(), "url_situacao": reverse("pedidos:kit_situacao", args=[pedido.numero]),
        "url_pagamento": reverse("pedidos:kit_pedido", args=[pedido.numero]),
        "texto_reservado": "O kit continua separado para você até o horário acima.",
    }


@login_required
def pedido(request, numero):
    """K04: pagar o kit (Pix), aguardando pagamento, confirmado (Ver meus cupons) ou expirado (HU-163)."""
    p = _pedido(request, numero)
    agora = timezone.now()
    erro_pix = None
    if request.method == "POST" and p.situacao in pc.ABERTOS:
        acao = request.POST.get("acao")
        if acao == "cancelar":
            evento = compra.evento_do_pedido(p)
            if pc.pagamentos.desistir(p.pk, obter_api()):
                messages.success(request, "Compra do kit cancelada. Nenhum valor foi cobrado.")
            return redirect(reverse("pagina_evento", args=[evento.slug]) + "#kits" if evento else "inicio")
        if acao == "pix":
            if not compra.pix_disponivel():
                messages.error(request, "Pagamento indisponível no momento. Tente mais tarde.")
                return redirect("pedidos:kit_pedido", numero=numero)
            _, erro_pix = pc.gerar_pix(p, obter_api(), agora)
            if erro_pix is None:
                return redirect("pedidos:kit_pedido", numero=numero)
            p.refresh_from_db()
        if acao == "simular" and simulacao_ligada():
            pc.simular_pagamento(p, agora)
            return redirect("pedidos:kit_pedido", numero=numero)
    contexto = _contexto(p, erro_pix)
    if p.situacao == Pedido.Situacao.CONFIRMADO:
        contexto["kits"] = [k for k in compra.meus_kits(request.user, agora) if k["pedido"].pk == p.pk]
    return render(request, "kits/pedido.html", contexto)


@login_required
def situacao(request, numero):
    """Fragmento do Pix consultado a cada 5 s; pago ou vencido, recarrega a tela do pedido."""
    p = _pedido(request, numero)
    if p.situacao != Pedido.Situacao.AGUARDANDO_PAGAMENTO:
        resposta = HttpResponse(status=204)
        resposta["HX-Redirect"] = reverse("pedidos:kit_pedido", args=[numero])
        return resposta
    return render(request, "pedidos/_pix.html", _contexto(p))


@login_required
def meus_kits(request):
    """Meus kits: os cupons de cada kit, os usos e o atalho para usar (HU-164)."""
    agora = timezone.now()
    api = obter_api()
    for p in compra.pendentes(request.user):
        pc.atualizar(p, agora, api)
    return render(request, "kits/meus_kits.html", {
        "kits": compra.meus_kits(request.user, agora), "pendentes": compra.pendentes(request.user),
    })
