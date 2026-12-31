"""Configurações › Regras de venda (S03, HU-112): padrões que todos os eventos herdam.

Mudanças valem para pedidos novos: o pedido em andamento guarda os próprios prazos
(``reservado_ate``/``expira_em``) e o limite foi conferido na reserva. Arrependimento, cancelamento
e correção ficam congelados no pedido na compra (``Pedido.regras_compra``, decisão B7 de 22/12/2026):
quem já comprou segue as regras que aceitou. Tudo vai para a auditoria.
"""
from types import SimpleNamespace

from django.db import transaction

from contas.equipe import auditar

from .models import RegrasVenda

CAMPOS = ("reserva_minutos", "prazo_pagamento_minutos", "limite_ingressos_por_pedido", "prazo_arrependimento_dias",
          "cancelamento_ate_horas_antes", "correcoes_por_ingresso", "correcao_ate_horas_antes")
RESERVAS = (5, 10, 15, 30)
PRAZOS_PAGAR = (10, 15, 30)


# Regras que o pedido guarda na compra (B7): valem para ele mesmo que as Regras de venda mudem depois.
CONGELADAS = ("prazo_arrependimento_dias", "cancelamento_ate_horas_antes", "correcoes_por_ingresso", "correcao_ate_horas_antes")


def atual():
    return RegrasVenda.objects.get_or_create(pk=1)[0]


def retrato(r=None):
    r = r or atual()
    return {c: getattr(r, c) for c in CONGELADAS}


def do_pedido(pedido):
    """As regras congeladas do pedido; o que faltar (pedido sem retrato) vem das regras de hoje."""
    guardadas = pedido.regras_compra or {}
    if all(c in guardadas for c in CONGELADAS):
        return SimpleNamespace(**{c: guardadas[c] for c in CONGELADAS})
    hoje = retrato()
    return SimpleNamespace(**{c: guardadas.get(c, hoje[c]) for c in CONGELADAS})


def dados_de(r):
    return {c: str(getattr(r, c)) for c in CAMPOS}


def ler(post):
    return {c: (post.get(c) or "").strip() for c in CAMPOS}


def _inteiro(texto):
    return int(texto) if texto.isdecimal() else None


def validar(d):
    erros, v = {}, {c: _inteiro(d[c]) for c in CAMPOS}
    if v["reserva_minutos"] not in RESERVAS:
        erros["reserva_minutos"] = "Escolha 5, 10, 15 ou 30 minutos."
    if v["prazo_pagamento_minutos"] not in PRAZOS_PAGAR:
        erros["prazo_pagamento_minutos"] = "Escolha 10, 15 ou 30 minutos."
    if v["limite_ingressos_por_pedido"] is None or not 1 <= v["limite_ingressos_por_pedido"] <= 20:
        erros["limite_ingressos_por_pedido"] = "De 1 a 20 ingressos."
    if v["prazo_arrependimento_dias"] is None or v["prazo_arrependimento_dias"] < 7:
        erros["prazo_arrependimento_dias"] = "No mínimo 7 dias (CDC art. 49)."
    elif v["prazo_arrependimento_dias"] > 90:
        erros["prazo_arrependimento_dias"] = "No máximo 90 dias."
    if v["cancelamento_ate_horas_antes"] is None or v["cancelamento_ate_horas_antes"] > 720:
        erros["cancelamento_ate_horas_antes"] = "De 0 a 720 horas."
    if v["correcoes_por_ingresso"] is None or v["correcoes_por_ingresso"] > 5:
        erros["correcoes_por_ingresso"] = "De 0 a 5 correções."
    if v["correcao_ate_horas_antes"] is None or v["correcao_ate_horas_antes"] > 720:
        erros["correcao_ate_horas_antes"] = "De 0 a 720 horas."
    return v, erros


def salvar(valores, usuario):
    """Grava e audita só o que mudou. Devolve a lista de campos alterados."""
    with transaction.atomic():
        r = RegrasVenda.objects.select_for_update().get_or_create(pk=1)[0]
        antes = {c: getattr(r, c) for c in CAMPOS}
        mudou = [c for c in CAMPOS if antes[c] != valores[c]]
        if not mudou:
            return []
        for c in mudou:
            setattr(r, c, valores[c])
        r.save(update_fields=[*mudou, "atualizado_em"])
        auditar(usuario, "regras_venda.alterar", "regras_venda", 1, depois={c: valores[c] for c in mudou},
                antes={c: antes[c] for c in mudou})
    return mudou


def limite_padrao():
    """Limite de ingressos por pedido que um tipo de ingresso novo herda (o produtor muda na etapa Ingresso)."""
    r = RegrasVenda.objects.filter(pk=1).first()
    return r.limite_ingressos_por_pedido if r else 6
