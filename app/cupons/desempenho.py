"""Desempenho do cupom (HU-137): usos, ingressos, receita e desconto por cupom.

Conta só o que foi pago: usos Confirmados de ingressos ainda ativos. Usos
Reservados (pedido aguardando pagamento) aparecem à parte; devolvidos não entram.
Os códigos de um lote viram uma linha só (o lote é uma promoção). Cupons de kit
ficam de fora: são o próprio produto vendido, não uma promoção.

Calculado a cada abertura da tela, sem cache: o número é o do momento.
"""
import io
from collections import OrderedDict
from decimal import Decimal

from comum import planilha
from pedidos.carrinho import brl
from pedidos.models import ItemPedido

from . import gestao
from .models import Cupom, UsoCupom

ORIGENS = [("", "Promocionais e cortesias"), (Cupom.Origem.PROMOCIONAL, "Promocional"), (Cupom.Origem.CORTESIA, "Cortesia")]
ORDENS = [("receita", "Maior receita"), ("desconto", "Maior desconto"), ("ingressos", "Mais ingressos"), ("codigo", "Código")]


def _vazia(chave, rotulo, cupom, eventos):
    return {"chave": chave, "rotulo": rotulo, "cupom": cupom, "eventos": eventos, "codigos": 0,
            "descricao": gestao.descricao(cupom), "origem": cupom.get_origem_display(),
            "usos": 0, "pedidos": set(), "ingressos": 0, "receita": Decimal("0"), "desconto": Decimal("0"),
            "aguardando": 0}


def linhas(eventos_permitidos, evento="", origem="", ordem="receita"):
    """Uma linha por cupom (ou por lote), com os números já somados."""
    cupons = Cupom.objects.filter(origem__in=[Cupom.Origem.PROMOCIONAL, Cupom.Origem.CORTESIA],
                                  eventos__in=eventos_permitidos).distinct()
    if evento:
        cupons = cupons.filter(eventos__pk=evento)
    if origem:
        cupons = cupons.filter(origem=origem)
    grupos = OrderedDict()
    por_cupom = {}
    for c in cupons.select_related("lote").prefetch_related("eventos", "faixas").order_by("-criado_em"):
        chave = f"lote-{c.lote_id}" if c.lote_id else f"cupom-{c.pk}"
        if chave not in grupos:
            rotulo = f"{c.lote.prefixo}-…" if c.lote_id else c.codigo
            grupos[chave] = _vazia(chave, rotulo, c, [e.nome for e in c.eventos.all()])
        grupos[chave]["codigos"] += 1
        por_cupom[c.pk] = grupos[chave]

    usos = (UsoCupom.objects.filter(cupom_id__in=por_cupom).exclude(situacao=UsoCupom.Situacao.DEVOLVIDO)
            .select_related("item"))
    pedidos_sem_item = set()
    for u in usos:
        g = por_cupom[u.cupom_id]
        if u.situacao == UsoCupom.Situacao.RESERVADO:
            g["aguardando"] += 1
            continue
        if u.item_id and u.item.situacao != ItemPedido.Situacao.ATIVO:
            continue  # reembolsado ou cancelado com a venda fechada: não gerou receita
        g["usos"] += 1
        g["pedidos"].add(u.pedido_id)
        g["desconto"] += u.valor_desconto
        if u.item_id:
            g["ingressos"] += 1
            g["receita"] += u.item.valor_final
        else:
            pedidos_sem_item.add((u.pedido_id, u.cupom_id))
    # Desconto por pedido: contam os ingressos ativos do pedido.
    for pedido_id, cupom_id in pedidos_sem_item:
        g = por_cupom[cupom_id]
        for valor in ItemPedido.objects.filter(pedido_id=pedido_id, tipo=ItemPedido.Tipo.INGRESSO,
                                               situacao=ItemPedido.Situacao.ATIVO).values_list("valor_final", flat=True):
            g["ingressos"] += 1
            g["receita"] += valor

    resultado = list(grupos.values())
    for g in resultado:
        g["pedidos"] = len(g["pedidos"])
        g["receita_brl"], g["desconto_brl"] = brl(g["receita"]), brl(g["desconto"])
        bruto = g["receita"] + g["desconto"]
        g["desconto_pct"] = round(g["desconto"] * 100 / bruto) if bruto else 0
    chaves = {"receita": lambda g: (-g["receita"], g["rotulo"]), "desconto": lambda g: (-g["desconto"], g["rotulo"]),
              "ingressos": lambda g: (-g["ingressos"], g["rotulo"]), "codigo": lambda g: g["rotulo"]}
    resultado.sort(key=chaves.get(ordem, chaves["receita"]))
    return resultado


def totais(linhas_):
    t = {k: sum(g[k] for g in linhas_) for k in ("usos", "pedidos", "ingressos", "receita", "desconto", "aguardando")}
    t["receita_brl"], t["desconto_brl"] = brl(t["receita"]), brl(t["desconto"])
    return t


def csv_texto(linhas_):
    saida = io.StringIO()
    saida.write("\ufeff")
    w = planilha.escritor(saida)
    w.writerow(["Cupom", "Tipo", "Códigos", "Eventos", "Desconto", "Usos pagos", "Pedidos", "Ingressos vendidos",
                "Receita gerada (R$)", "Desconto concedido (R$)", "Desconto sobre o bruto (%)", "Aguardando pagamento"])
    for g in linhas_:
        w.writerow([g["rotulo"], g["origem"], g["codigos"], ", ".join(g["eventos"]), g["descricao"], g["usos"],
                    g["pedidos"], g["ingressos"], f"{g['receita']:.2f}".replace(".", ","),
                    f"{g['desconto']:.2f}".replace(".", ","), g["desconto_pct"], g["aguardando"]])
    return saida.getvalue()
