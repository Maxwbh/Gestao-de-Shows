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
    if tipo in ("valor_ingresso", "valor_pedido"):
        # Por pedido: aqui é o 1º ingresso; os seguintes recebem o que sobrar (``aplicar_cupom``).
        return min(preco, valor)
    raise CupomRecusado("Cupom não disponível para esta compra")


def eh_inteira(tipo_entrada):
    return (not tipo_entrada.eh_meia_entrada and tipo_entrada.regra_preco == "percentual"
            and tipo_entrada.percentual_inteira == 100)


def ingressos_do_pedido(item):
    """Quantos ingressos há no pedido (ou no carrinho) do item, para o mínimo e o máximo do cupom (HU-132)."""
    if getattr(item, "pedido_id", None):
        return item.pedido.itens.filter(tipo="ingresso").count()
    if getattr(item, "carrinho_id", None):
        return item.carrinho.itens.count()
    return 1


def texto_quantidade(minimo, maximo):
    if minimo and maximo:
        return f"de {minimo} a {maximo} ingressos" if minimo != maximo else f"de {minimo} ingresso{'s' if minimo > 1 else ''}"
    if minimo:
        return f"a partir de {minimo} ingressos"
    return f"até {maximo} ingresso{'s' if maximo > 1 else ''}"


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
    # Ingresso de R$ 0,00 não recebe cupom (decisão do usuário, 30/12/2026): não há o que descontar e gastaria um uso.
    preco = getattr(item, "preco_unitario", None)
    if preco is None and getattr(item, "tipo_ingresso", None) is not None:
        from pedidos.carrinho import preco as preco_do_carrinho

        preco = preco_do_carrinho(item.tipo_ingresso, item.tipo_entrada)
    if preco is not None and preco <= 0:
        raise CupomRecusado("Ingresso gratuito não recebe cupom")
    inteira = eh_inteira(item.tipo_entrada)
    if cupom.vale_para == Cupom.ValePara.SO_INTEIRA and not inteira:
        raise CupomRecusado("Cupom não disponível para esta compra: vale só na Inteira")
    if cupom.vale_para == Cupom.ValePara.SO_MEIA and not item.tipo_entrada.eh_meia_entrada:
        raise CupomRecusado("Cupom não disponível para esta compra: vale só na Meia")
    if cupom.tipos_ingresso.exists() and not cupom.tipos_ingresso.filter(pk=item.tipo_ingresso_id).exists():
        raise CupomRecusado("Cupom não vale para este ingresso")
    if cupom.min_ingressos_pedido or cupom.max_ingressos_pedido:
        n = ingressos_do_pedido(item)
        if (cupom.min_ingressos_pedido and n < cupom.min_ingressos_pedido) or (
                cupom.max_ingressos_pedido and n > cupom.max_ingressos_pedido):
            raise CupomRecusado("Cupom vale para pedidos " + texto_quantidade(cupom.min_ingressos_pedido, cupom.max_ingressos_pedido))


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
        # R$ por pedido (HU-131): 1 uso no pedido; os outros ingressos do mesmo pedido levam o saldo do valor.
        if cupom.tipo_desconto == "valor_pedido":
            no_pedido = UsoCupom.objects.filter(cupom=cupom, pedido=item.pedido).exclude(situacao="devolvido")
            if no_pedido.exists():
                saldo = cupom.valor_desconto - sum(u.valor_desconto for u in no_pedido)
                if saldo <= 0:
                    raise CupomRecusado("O desconto do cupom já foi todo usado neste pedido")
                return UsoCupom.objects.create(cupom=cupom, pedido=item.pedido, item=item, usuario=usuario,
                                               valor_desconto=min(saldo, item.preco_unitario))
        if cupom.usos_por_cpf and usos_do_comprador(cupom, usuario) >= cupom.usos_por_cpf:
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


def usos_do_comprador(cupom, usuario):
    """Usos por CPF: por pedido quando o desconto é por pedido, senão por ingresso."""
    usos = UsoCupom.objects.filter(cupom=cupom, usuario=usuario).exclude(situacao="devolvido")
    if cupom.tipo_desconto == "valor_pedido":
        return usos.values("pedido").distinct().count()
    return usos.count()


def devolver_usos(usos):
    """Marca os usos como devolvidos e devolve o saldo do cupom (HU-132).

    Desconto por pedido conta 1 uso por pedido: o saldo volta só quando o último
    uso ativo daquele cupom no pedido é devolvido.
    """
    from django.utils import timezone

    for uso in usos:
        if UsoCupom.objects.filter(pk=uso.pk).exclude(situacao="devolvido").update(
                situacao="devolvido", devolvido_em=timezone.now()) != 1:
            continue
        por_pedido = Cupom.objects.filter(pk=uso.cupom_id, tipo_desconto="valor_pedido").exists()
        if por_pedido and UsoCupom.objects.filter(cupom_id=uso.cupom_id, pedido_id=uso.pedido_id).exclude(
                situacao="devolvido").exists():
            continue
        Cupom.objects.devolver_uso(uso.cupom_id)
        # Cupom de kit regerado (HU-183): o uso volta para o código novo.
        from kits.regerar import devolver_uso_substituido

        devolver_uso_substituido(uso.cupom_id)
