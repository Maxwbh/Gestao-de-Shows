"""Participantes do evento — E02 (HU-101).

Um participante = 1 ingresso comprado (item do pedido). Ficam de fora as reservas
que nunca viraram pagamento (reservado, expirado) e os pagos após expirar, que são
do Financeiro (HU-121).

Situação: Presente (entrou na portaria) · Pago · Aguardando (Pix gerado) · Cancelado.
Origem: Kit (cupom de kit), Cortesia (cupom de cortesia) ou Venda.
"""
import io

from django.db.models import Case, CharField, Exists, OuterRef, Prefetch, Q, Value, When

from comum import planilha
from contas.cpf import mascarar, so_digitos
from cupons.models import Cupom, UsoCupom
from pedidos.models import ItemPedido, Pedido
from portaria.models import Entrada

LISTADOS = [Pedido.Situacao.CONFIRMADO, Pedido.Situacao.PARCIALMENTE_REEMBOLSADO, Pedido.Situacao.AGUARDANDO_PAGAMENTO,
            Pedido.Situacao.CANCELADO, Pedido.Situacao.REEMBOLSADO]
SITUACOES = {"pago": "Pago", "aguardando": "Aguardando", "cancelado": "Cancelado", "presente": "Presente"}
ORIGENS = {"venda": "Venda", "kit": "Kit", "cortesia": "Cortesia"}
POR_PAGINA = 50


def _usos_validos():
    return UsoCupom.objects.filter(item=OuterRef("pk")).exclude(situacao=UsoCupom.Situacao.DEVOLVIDO)


def consulta(sessoes):
    """Itens de ingresso das sessões, anotados com situação e origem (filtráveis no banco)."""
    return (
        ItemPedido.objects.filter(tipo=ItemPedido.Tipo.INGRESSO, sessao__in=sessoes, pedido__situacao__in=LISTADOS)
        .annotate(
            presente=Exists(Entrada.objects.filter(ingresso__item=OuterRef("pk"))),
            cupom_kit=Exists(_usos_validos().filter(cupom__origem=Cupom.Origem.KIT)),
            cupom_cortesia=Exists(_usos_validos().filter(cupom__origem=Cupom.Origem.CORTESIA)),
        )
        .annotate(
            situacao_lista=Case(
                When(Q(situacao__in=[ItemPedido.Situacao.CANCELADO, ItemPedido.Situacao.REEMBOLSADO])
                     | Q(pedido__situacao__in=[Pedido.Situacao.CANCELADO, Pedido.Situacao.REEMBOLSADO]), then=Value("cancelado")),
                When(presente=True, then=Value("presente")),
                When(pedido__situacao=Pedido.Situacao.AGUARDANDO_PAGAMENTO, then=Value("aguardando")),
                default=Value("pago"), output_field=CharField(),
            ),
            origem_lista=Case(
                When(cupom_kit=True, then=Value("kit")),
                When(cupom_cortesia=True, then=Value("cortesia")),
                default=Value("venda"), output_field=CharField(),
            ),
        )
        .select_related("pedido__comprador", "sessao__evento_local__local", "tipo_ingresso", "tipo_entrada", "ingresso")
        .prefetch_related(Prefetch("usos_cupom", queryset=UsoCupom.objects.exclude(situacao=UsoCupom.Situacao.DEVOLVIDO)
                                   .select_related("cupom")))
        .order_by("participante_nome", "pk")
    )


def filtrar(qs, q="", situacao="", origem="", entrada=""):
    q = q.strip().lstrip("#")
    if q:
        filtro = Q(participante_nome__icontains=q) | Q(participante_email__icontains=q)
        digitos = so_digitos(q)
        if digitos and digitos == q.replace(".", "").replace("-", ""):
            filtro |= Q(pedido__numero=int(digitos)) if len(digitos) < 11 else Q()
            filtro |= Q(pedido__comprador__cpf__contains=digitos) if len(digitos) >= 3 else Q()
        qs = qs.filter(filtro)
    if situacao in SITUACOES:
        qs = qs.filter(situacao_lista=situacao)
    if origem in ORIGENS:
        qs = qs.filter(origem_lista=origem)
    if entrada.isdecimal():
        qs = qs.filter(tipo_entrada_id=int(entrada))
    return qs


def linha(item):
    """Dados de uma linha da tabela e do CSV. O CPF é o do comprador, mascarado."""
    uso = next(iter(item.usos_cupom.all()), None)
    tipo = item.tipo_entrada.nome
    if uso:
        rotulo = {"kit": "cupom de kit", "cortesia": "cupom de cortesia"}.get(uso.cupom.origem, "cupom")
        tipo += f" · {rotulo} {uso.cupom.codigo}"
    ingresso = getattr(item, "ingresso", None)
    return {
        "item": item,
        "nome": item.participante_nome or item.pedido.comprador.nome,
        "email": item.participante_email or item.pedido.comprador.email,
        "cpf": mascarar(item.pedido.comprador.cpf or ""),
        "sessao": item.sessao,
        "tipo": tipo,
        "origem": item.origem_lista,
        "origem_texto": ORIGENS[item.origem_lista],
        "pedido": item.pedido.numero,
        "situacao": item.situacao_lista,
        "situacao_texto": SITUACOES[item.situacao_lista],
        "ingresso": ingresso,
        "pode_reenviar": ingresso is not None and ingresso.situacao == ingresso.Situacao.DISPONIVEL
        and item.situacao_lista in ("pago", "presente"),
    }


def csv_texto(itens, fuso):
    saida = io.StringIO()
    w = planilha.escritor(saida)
    w.writerow(["Participante", "E-mail", "CPF do comprador", "Sessão", "Local", "Tipo", "Origem", "Pedido", "Situação"])
    for item in itens:
        li = linha(item)
        w.writerow([li["nome"], li["email"], li["cpf"], li["sessao"].inicio.astimezone(fuso).strftime("%d/%m/%Y %H:%M"),
                    li["sessao"].evento_local.local.nome, li["tipo"], li["origem_texto"], li["pedido"], li["situacao_texto"]])
    # BOM para o Excel abrir em UTF-8.
    return "﻿" + saida.getvalue()
