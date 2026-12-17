"""Aplicação de cupom por ingresso, com faixas (HU-052, HU-132, HU-165).

Referência da ordem das gravações; a tela chama isto ao criar o pedido, para cada
ingresso que recebeu um cupom. O comprador precisa estar logado.
"""
from decimal import ROUND_HALF_UP, Decimal

from django.db import transaction
from django.db.models import Count

from .models import Cupom, UsoCupom


class CupomRecusado(Exception):
    """Cupom esgotado, pausado, fora do evento ou já usado neste ingresso."""


def calcular_desconto(tipo, valor, preco):
    if tipo == "gratuito":
        return preco
    if tipo == "percentual":
        return min(preco, (preco * valor / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    if tipo == "valor_ingresso":
        return min(preco, valor)
    raise CupomRecusado("Cupom não disponível para esta compra")


def eh_inteira(tipo_entrada):
    return (not tipo_entrada.eh_meia_entrada and tipo_entrada.regra_preco == "percentual"
            and tipo_entrada.percentual_inteira == 100)


def validar_para(cupom, item, usuario, agora):
    """Regras que não dependem de disputa (HU-052, HU-132, HU-164). A tela usa
    a mesma função no carrinho, só para mostrar o desconto previsto."""
    if cupom.valido_de and agora < cupom.valido_de:
        raise CupomRecusado("Cupom ainda não está válido")
    if cupom.valido_ate and agora >= cupom.valido_ate:
        raise CupomRecusado("Cupom expirado")
    if not cupom.eventos.filter(pk=item.sessao.evento.pk).exists():
        raise CupomRecusado("Cupom não vale para este evento")
    # Cortesia nominal (HU-035): só a conta com o e-mail convidado usa.
    if cupom.origem == Cupom.Origem.CORTESIA and (
            getattr(usuario, "email", "") or "").strip().lower() != cupom.destinatario_email.strip().lower():
        raise CupomRecusado("Cupom de cortesia de outra pessoa: entre com a conta do e-mail que recebeu o convite")
    inteira = eh_inteira(item.tipo_entrada)
    if cupom.vale_para == Cupom.ValePara.SO_INTEIRA and not inteira:
        raise CupomRecusado("Cupom não disponível para esta compra: vale só na Inteira")
    if cupom.vale_para == Cupom.ValePara.SO_MEIA and not item.tipo_entrada.eh_meia_entrada:
        raise CupomRecusado("Cupom não disponível para esta compra: vale só na Meia")
    if cupom.tipos_ingresso.exists() and not cupom.tipos_ingresso.filter(pk=item.tipo_ingresso_id).exists():
        raise CupomRecusado("Cupom não vale para este ingresso")


def aplicar_cupom(cupom_id, item, usuario, agora):
    """Reserva 1 uso do cupom para ``item`` e devolve o UsoCupom.

    A linha do cupom fica bloqueada (SELECT … FOR UPDATE) até o commit: duas
    compras ao mesmo tempo não pegam a mesma vaga de faixa. Com a linha
    bloqueada, conta os usos não devolvidos de cada faixa e escolhe a primeira
    com vaga; sem vaga em nenhuma, vale o desconto do próprio cupom.
    """
    with transaction.atomic():
        cupom = Cupom.objects.select_for_update().get(pk=cupom_id)
        validar_para(cupom, item, usuario, agora)
        # Usos por CPF: contados com a linha do cupom bloqueada (HU-132).
        if cupom.usos_por_cpf and UsoCupom.objects.filter(cupom=cupom, usuario=usuario).exclude(
                situacao="devolvido").count() >= cupom.usos_por_cpf:
            raise CupomRecusado("Você já usou este cupom o máximo de vezes")
        if not Cupom.objects.reservar_uso(cupom.pk):
            raise CupomRecusado("Cupom esgotado ou indisponível")
        em_uso = dict(
            UsoCupom.objects.filter(cupom=cupom, faixa__isnull=False)
            .exclude(situacao="devolvido")
            .values_list("faixa").annotate(n=Count("id"))
        )
        faixa = next((f for f in cupom.faixas.order_by("ordem") if em_uso.get(f.pk, 0) < f.quantidade), None)
        regra = faixa or cupom
        desconto = calcular_desconto(regra.tipo_desconto, regra.valor_desconto, item.preco_unitario)
        return UsoCupom.objects.create(
            cupom=cupom, pedido=item.pedido, item=item, usuario=usuario, faixa=faixa, valor_desconto=desconto
        )
