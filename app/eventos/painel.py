"""Painel do evento — E01 (HU-100).

Indicadores, vendas por dia, ocupação por sessão e vendas por ingresso. Tudo é
consulta sobre pedidos, reembolsos, cupons e entradas: não há tabela própria.

Definições:
- Vendido = item de ingresso ativo em pedido pago (confirmado ou parcialmente reembolsado).
- Valor pago = itens de pedidos pagos (inclusive os depois reembolsados) − reembolsos
  concluídos desses itens. Sem filtro de sessão, soma ingressos e kits.
- Aguardando pagamento = pedidos com Pix gerado e reserva ativa.
"""
from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncDate

from cupons.models import Cupom
from financeiro.models import ItemReembolso, Reembolso
from pedidos.carrinho import brl
from pedidos.models import ItemPedido, Pedido
from portaria.models import Entrada

from . import publicacao
from .models import JanelaVenda

PAGOS = [Pedido.Situacao.CONFIRMADO, Pedido.Situacao.PARCIALMENTE_REEMBOLSADO]
JA_PAGOS = PAGOS + [Pedido.Situacao.REEMBOLSADO]
DIAS_GRAFICO = 14


def _vendidos(sessoes):
    return ItemPedido.objects.filter(tipo=ItemPedido.Tipo.INGRESSO, situacao=ItemPedido.Situacao.ATIVO,
                                     pedido__situacao__in=PAGOS, sessao__in=sessoes)


def _itens_pagos(evento, sessoes, todas):
    filtro = Q(tipo=ItemPedido.Tipo.INGRESSO, sessao__in=sessoes)
    if todas:
        filtro |= Q(tipo=ItemPedido.Tipo.KIT, kit__evento=evento)
    return ItemPedido.objects.filter(filtro, pedido__situacao__in=JA_PAGOS)


def _soma(qs, campo):
    return qs.aggregate(t=Sum(campo))["t"] or Decimal("0")


def _local(dt, evento):
    return dt.astimezone(publicacao._fuso(evento))


def indicadores(evento, sessoes, todas, agora):
    vendidos = _vendidos(sessoes)
    capacidade = sum(s.evento_local.capacidade for s in sessoes)
    hoje = _local(agora, evento).date()
    n_vendidos = vendidos.count()
    vendidos_hoje = sum(1 for c in vendidos.values_list("pedido__confirmado_em", flat=True) if c and _local(c, evento).date() == hoje)

    pagos = _itens_pagos(evento, sessoes, todas)
    devolvido = _soma(ItemReembolso.objects.filter(item__in=pagos, reembolso__situacao=Reembolso.Situacao.CONCLUIDO), "valor")
    valor_pago = _soma(pagos, "valor_final") - devolvido

    filtro_espera = Q(itens__tipo=ItemPedido.Tipo.INGRESSO, itens__sessao__in=sessoes)
    if todas:
        filtro_espera |= Q(itens__tipo=ItemPedido.Tipo.KIT, itens__kit__evento=evento)
    aguardando = Pedido.objects.filter(filtro_espera, situacao=Pedido.Situacao.AGUARDANDO_PAGAMENTO).distinct().count()

    cortesias = Cupom.objects.filter(eventos=evento, origem=Cupom.Origem.CORTESIA).exclude(situacao=Cupom.Situacao.CANCELADO)
    c = cortesias.aggregate(emitidas=Count("pk"), usadas=Sum("usos_feitos"), enviadas=Count("pk", filter=Q(enviado_em__isnull=False)))

    kits = Cupom.objects.filter(eventos=evento, origem=Cupom.Origem.KIT, situacao=Cupom.Situacao.ATIVO)
    kit = None
    if kits.exists():
        com_limite = kits.filter(limite_usos__isnull=False).aggregate(limite=Sum("limite_usos"), feitos=Sum("usos_feitos"))
        kit = {"cupons": kits.count(), "restantes": (com_limite["limite"] or 0) - (com_limite["feitos"] or 0),
               "feitos": _soma(kits, "usos_feitos"), "ilimitados": kits.filter(limite_usos__isnull=True).count()}

    entradas = Entrada.objects.filter(sessao__in=sessoes)
    return {
        "vendidos": n_vendidos, "capacidade": capacidade, "vendidos_hoje": vendidos_hoje,
        "percentual": round(n_vendidos * 100 / capacidade, 1) if capacidade else 0,
        "valor_pago": brl(valor_pago), "devolvido": brl(devolvido) if devolvido else "",
        "aguardando": aguardando,
        "cortesias": {"emitidas": c["emitidas"], "usadas": c["usadas"] or 0, "enviadas": c["enviadas"]},
        "kit": kit,
        "entradas": entradas.count(),
        "entradas_hoje": sum(1 for r in entradas.values_list("registrada_em", flat=True) if _local(r, evento).date() == hoje),
    }


def vendas_por_dia(evento, sessoes, agora):
    """Ingressos vendidos por dia (data do pagamento), últimos 14 dias com hoje."""
    hoje = _local(agora, evento).date()
    inicio = hoje - timedelta(days=DIAS_GRAFICO - 1)
    contagem = dict(
        _vendidos(sessoes).filter(pedido__confirmado_em__isnull=False)
        .annotate(dia=TruncDate("pedido__confirmado_em", tzinfo=publicacao._fuso(evento)))
        .filter(dia__gte=inicio).values_list("dia").annotate(n=Count("pk")).values_list("dia", "n")
    )
    maior = max(contagem.values(), default=0)
    dias = []
    for i in range(DIAS_GRAFICO):
        d = inicio + timedelta(days=i)
        n = contagem.get(d, 0)
        dias.append({"dia": d, "n": n, "altura": round(n * 100 / maior) if maior else 0, "hoje": d == hoje})
    return {"dias": dias, "total": sum(contagem.values())}


def ocupacao(sessoes):
    por_sessao = dict(_vendidos(sessoes).values_list("sessao").annotate(n=Count("pk")).values_list("sessao", "n"))
    linhas = []
    for s in sessoes:
        cap = s.evento_local.capacidade
        v = por_sessao.get(s.pk, 0)
        linhas.append({"sessao": s, "vendidos": v, "capacidade": cap, "disponiveis": max(cap - s.ocupados, 0),
                       "reservados": max(s.ocupados - v, 0), "percentual": min(round(v * 100 / cap), 100) if cap else 0})
    return linhas


def por_ingresso(sessoes):
    linhas = (_vendidos(sessoes).values("tipo_ingresso__nome", "tipo_entrada__nome", "tipo_ingresso__ordem")
              .annotate(n=Count("pk"), valor=Sum("valor_final"), cupom=Count("pk", filter=Q(desconto__gt=0)))
              .order_by("tipo_ingresso__ordem", "tipo_ingresso__nome", "tipo_entrada__nome"))
    return [{**li, "valor": brl(li["valor"])} for li in linhas]


def janelas(evento, agora):
    """Cartões Venda de kits e Venda de ingressos (HU-181) com o botão de abrir ou fechar."""
    cartoes = []
    for tipo, rotulo in JanelaVenda.Tipo.choices:
        j = publicacao.janela(evento, tipo)
        est = publicacao.estado(evento, j, agora, tipo=tipo)
        aberta = est["selo"] == "Aberta"
        cartoes.append({"tipo": tipo, "rotulo": rotulo, "janela": j, **est, "aberta": aberta,
                        "botao": f"Fechar {rotulo.lower()}" if aberta else f"Abrir {rotulo.lower()}"})
    return cartoes


@transaction.atomic
def alternar_venda(evento, tipo, abrir, usuario, agora):
    """Abre ou fecha uma venda na hora (override manual). Devolve os motivos se não pode abrir."""
    if abrir:
        motivos = publicacao.requisitos_venda(evento, tipo)
        if motivos:
            return motivos
    j, criada = JanelaVenda.objects.select_for_update().get_or_create(evento=evento, tipo=tipo)
    antes = None if criada else publicacao._descrever(j)
    j.estado_manual = JanelaVenda.Manual.ABERTA if abrir else JanelaVenda.Manual.FECHADA
    j.bloqueio_motivo = ""
    j.save()
    publicacao.auditar(usuario, "venda.abrir" if abrir else "venda.fechar", evento, {"tipo": tipo, **publicacao._descrever(j)}, antes)
    publicacao.registrar_abertura(evento, agora)
    return []
