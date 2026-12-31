"""Reserva do pedido de ingressos: várias sessões e eventos, com cupons
(HU-050, HU-052, HU-132, HU-165). Referência da ordem das gravações.

Tudo numa transação, que começa quando o comprador logado continua do
carrinho para o pagamento:

1. Lugares de cada sessão, em ordem de id da sessão (UPDATE condicional).
2. Estoque de cada tipo de ingresso na sessão: limite por sessão e máximo de
   Meias (``EstoqueSessao``), em ordem de (sessão, tipo de ingresso).
3. Pedido e itens.
4. Cupom de cada ingresso, em ordem de id do cupom (SELECT … FOR UPDATE).
5. Totais do pedido.

Bloquear sempre na mesma ordem evita que duas compras com as mesmas sessões
ou cupons esperem uma pela outra (deadlock). Qualquer recusa desfaz tudo:
nenhum lugar fica preso e nenhum uso de cupom é gasto; o carrinho continua
como estava e a tela mostra o motivo.
"""
from collections import Counter
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import F

from cupons.models import Cupom
from cupons.servicos import CupomRecusado, aplicar_cupom
from eventos.models import Sessao
from ingressos.models import EstoqueSessao

from .models import ItemPedido, Pedido


class SemLugar(Exception):
    """Sessão sem lugares para a quantidade pedida."""

    def __init__(self, sessao_id):
        super().__init__("Esgotado nesta sessão")
        self.sessao_id = sessao_id


class IngressoEsgotado(SemLugar):
    """O tipo de ingresso atingiu o limite da sessão (quantidade_por_sessao)."""


class MeiasEsgotadas(SemLugar):
    """A sessão atingiu o máximo de Meias (HU-032); a Inteira ainda pode ter lugar."""


class LimitePorPedido(Exception):
    """Mais ingressos de um tipo do que o limite por pedido (HU-030)."""


def conta_no_maximo_meias(tipo_entrada):
    # Idoso (60+) é meia, mas fica fora do máximo de Meias (HU-032).
    return tipo_entrada.eh_meia_entrada and tipo_entrada.conta_no_maximo_meias


@dataclass
class ItemCompra:
    sessao: Sessao
    tipo_ingresso: object
    tipo_entrada: object
    preco: Decimal
    codigo_cupom: str = ""
    sem_cupom: bool = False
    participante_nome: str = ""
    participante_email: str = ""


def reservar_pedido(comprador, itens, numero, agora, prazo_reserva=timedelta(minutes=5)):
    """Cria o pedido reservado com todos os ingressos do carrinho, ou nada.

    Levanta ``SemLugar`` ou ``CupomRecusado`` (com o motivo); em ambos os
    casos a transação é desfeita por inteiro.
    """
    por_tipo = Counter(i.tipo_ingresso.pk for i in itens)
    for i in itens:
        if por_tipo[i.tipo_ingresso.pk] > i.tipo_ingresso.limite_por_pedido:
            raise LimitePorPedido(f"Até {i.tipo_ingresso.limite_por_pedido} ingressos por pedido")
    with transaction.atomic():
        por_sessao = Counter(i.sessao.pk for i in itens)
        for sessao_id in sorted(por_sessao):
            if not Sessao.objects.reservar_lugares(sessao_id, por_sessao[sessao_id]):
                raise SemLugar(sessao_id)
        estoque = {}
        for i in itens:
            chave = (i.sessao.pk, i.tipo_ingresso.pk)
            n, meias, tipo = estoque.get(chave, (0, 0, i.tipo_ingresso))
            estoque[chave] = (n + 1, meias + conta_no_maximo_meias(i.tipo_entrada), tipo)
        for (sessao_id, _), (n, meias, tipo) in sorted(estoque.items()):
            if not EstoqueSessao.objects.reservar(tipo, sessao_id, n, meias):
                # Sem as Meias cabe? Então o que acabou foram as Meias.
                if meias and EstoqueSessao.objects.filter(tipo_ingresso=tipo, sessao_id=sessao_id).filter(
                        **({} if tipo.quantidade_por_sessao is None else
                           {"ocupados__lte": tipo.quantidade_por_sessao - n})).exists():
                    raise MeiasEsgotadas(sessao_id)
                raise IngressoEsgotado(sessao_id)

        pedido = Pedido.objects.create(
            numero=numero, tipo=Pedido.Tipo.INGRESSOS, comprador=comprador,
            reserva_expira_em=agora + prazo_reserva,
        )
        criados = [
            (i, ItemPedido.objects.create(
                pedido=pedido, tipo=ItemPedido.Tipo.INGRESSO, sessao=i.sessao, tipo_ingresso=i.tipo_ingresso,
                tipo_entrada=i.tipo_entrada, conta_no_maximo_meias=conta_no_maximo_meias(i.tipo_entrada),
                participante_nome=i.participante_nome, sem_cupom=i.sem_cupom,
                participante_email=i.participante_email, preco_unitario=i.preco, valor_final=i.preco,
            ))
            for i in itens
        ]

        codigos = {i.codigo_cupom.strip().upper() for i, _ in criados if i.codigo_cupom.strip()}
        cupons = {c.codigo_normalizado: c.pk for c in Cupom.objects.filter(codigo_normalizado__in=codigos)}
        faltando = codigos - cupons.keys()
        if faltando:
            raise CupomRecusado("Cupom não encontrado: " + ", ".join(sorted(faltando)))
        com_cupom = sorted(
            ((cupons[i.codigo_cupom.strip().upper()], n, item) for n, (i, item) in enumerate(criados) if i.codigo_cupom.strip()),
            key=lambda t: (t[0], t[1]),
        )
        for cupom_id, _, item in com_cupom:
            uso = aplicar_cupom(cupom_id, item, comprador, agora)
            ItemPedido.objects.filter(pk=item.pk).update(
                desconto=uso.valor_desconto, valor_final=F("preco_unitario") - uso.valor_desconto
            )

        subtotal = sum((i.preco for i in itens), Decimal("0"))
        desconto = sum((u.valor_desconto for u in pedido.usos_cupom.all()), Decimal("0"))
        Pedido.objects.filter(pk=pedido.pk).update(subtotal=subtotal, desconto=desconto, total=subtotal - desconto)
        pedido.refresh_from_db()
        return pedido
