"""Cobranças na Cobranca-API e avisos de pagamento — EP06 e EP13
(HU-053, 054, 057, 121).
"""
from django.db import models
from django.db.models import Q

from comum.models import Dinheiro, MeioPagamento, ModeloBase


class Cobranca(ModeloBase):
    """Pix dinâmico, link de pagamento do C6 (cartão) ou boleto (Release 2).

    Expira com o prazo para pagar (padrão 15 min, HU-050); ao expirar, o Pix ou
    o link é cancelado na Cobranca-API.
    """

    class Situacao(models.TextChoices):
        CRIADA = "criada", "Aguardando pagamento"
        PAGA = "paga", "Paga"
        EXPIRADA = "expirada", "Expirada"
        CANCELADA = "cancelada", "Cancelada"
        FALHOU = "falhou", "Falhou ao criar"

    pedido = models.ForeignKey("pedidos.Pedido", on_delete=models.PROTECT, related_name="cobrancas")
    meio = models.CharField(max_length=10, choices=MeioPagamento.choices)
    valor = Dinheiro(help_text="Valor do pedido")
    # Cartão (HU-007, HU-054): parcelas e total com acréscimo calculado.
    parcelas = models.PositiveSmallIntegerField(default=1)
    acrescimo = Dinheiro(default=0)
    valor_cobrado = Dinheiro(help_text="valor + acréscimo")
    # Identificadores e dados da Cobranca-API.
    id_externo = models.CharField(max_length=80, unique=True, help_text="txid do Pix, id do link ou do boleto")
    pix_copia_e_cola = models.TextField(blank=True)
    link_pagamento = models.URLField(max_length=500, blank=True)
    linha_digitavel = models.CharField(max_length=60, blank=True, help_text="Boleto, Release 2")
    expira_em = models.DateTimeField()
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.CRIADA)
    pago_em = models.DateTimeField(null=True, blank=True)
    valor_pago = Dinheiro(null=True, blank=True)

    class Meta:
        verbose_name = "cobrança"
        constraints = [
            # Uma cobrança em aberto por pedido.
            models.UniqueConstraint(fields=["pedido"], condition=Q(situacao="criada"), name="uma_cobranca_aberta_por_pedido"),
            models.CheckConstraint(condition=Q(parcelas__gte=1, parcelas__lte=12), name="cobranca_parcelas_1_a_12"),
        ]


class AvisoPagamento(models.Model):
    """Evento assinado (HMAC) recebido da Cobranca-API (HU-121).

    A chave única impede processar o mesmo aviso duas vezes; avisos duplicados
    ou fora de ordem ficam registrados com o resultado.
    """

    class Resultado(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        PROCESSADO = "processado", "Processado"
        DUPLICADO = "duplicado", "Duplicado (ignorado)"
        DIVERGENTE = "divergente", "Divergente (valor, moeda ou identificador)"
        APOS_EXPIRAR = "apos_expirar", "Pago após expirar (fila financeira)"
        ASSINATURA_INVALIDA = "assinatura_invalida", "Assinatura inválida"

    chave_evento = models.CharField(max_length=120, unique=True)
    tipo = models.CharField(max_length=60)
    cobranca = models.ForeignKey(Cobranca, on_delete=models.PROTECT, null=True, blank=True, related_name="avisos")
    payload = models.JSONField()
    assinatura_valida = models.BooleanField()
    recebido_em = models.DateTimeField(auto_now_add=True)
    processado_em = models.DateTimeField(null=True, blank=True)
    resultado = models.CharField(max_length=20, choices=Resultado.choices, default=Resultado.PENDENTE)
    detalhe = models.TextField(blank=True)

    class Meta:
        verbose_name = "aviso de pagamento"
        verbose_name_plural = "avisos de pagamento"
