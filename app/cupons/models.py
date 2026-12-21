"""Cupons promocionais, de cortesia e de kit — EP10 e EP14
(HU-035, 052, 130 a 135, 164, 165, 183).

Uma só tabela para os três tipos: o código é único na produtora sem diferenciar
maiúsculas (HU-130) e a compra trata todos pela mesma regra de uso.

Uso = 1 ingresso com desconto (valor por pedido conta 1 uso por pedido).
``usos_feitos`` inclui usos reservados em pedidos aguardando pagamento
(HU-183) e volta quando o pedido expira ou é cancelado (HU-132, HU-164).

Faixas (usuário, 09/12/2026): o cupom pode dar descontos diferentes conforme o
uso. Ex.: DESCONTO100 dá 100% nos 2 primeiros usos e 20% nos demais. As faixas
contam no total do cupom, em qualquer compra; um uso devolvido libera a vaga da
faixa. Sem faixas, todo uso tem o desconto do cupom.
"""
from django.db import models
from django.db.models import F, Q

from comum.models import ModeloBase, TipoDesconto


class CupomQuerySet(models.QuerySet):
    def reservar_uso(self, cupom_id):
        """Reserva 1 uso do cupom de forma atômica (HU-052, HU-165).

        Cupom ilimitado tem ``limite_usos`` vazio (NULL) e precisa entrar no
        filtro de forma explícita, porque ``usos_feitos < NULL`` nunca é verdadeiro:

            UPDATE cupons_cupom SET usos_feitos = usos_feitos + 1
            WHERE id = :cupom AND situacao = 'ativo'
              AND (limite_usos IS NULL OR usos_feitos < limite_usos)

        Devolve True só se a linha foi alterada; com False o cupom não é aplicado,
        o item volta ao carrinho sem o desconto e o total é recalculado.
        """
        return self.filter(pk=cupom_id, situacao="ativo").filter(
            Q(limite_usos__isnull=True) | Q(usos_feitos__lt=F("limite_usos"))
        ).update(usos_feitos=F("usos_feitos") + 1) == 1

    def devolver_uso(self, cupom_id):
        """Devolve 1 uso (pedido expirado, cancelado ou reembolsado com a venda aberta)."""
        return self.filter(pk=cupom_id, usos_feitos__gt=0).update(usos_feitos=F("usos_feitos") - 1) == 1


class LoteCupons(ModeloBase):
    """Lote de cupons gerados em massa (HU-133): um prefixo, a quantidade e as
    regras; cada código do lote é de uso único (``limite_usos=1``)."""

    prefixo = models.CharField(max_length=20)
    prefixo_normalizado = models.CharField(max_length=20, unique=True, editable=False)
    quantidade = models.PositiveIntegerField()
    criado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")

    class Meta:
        verbose_name = "lote de cupons"
        verbose_name_plural = "lotes de cupons"
        constraints = [models.CheckConstraint(condition=Q(quantidade__gt=0, quantidade__lte=10000), name="lote_ate_10000")]

    def save(self, *args, **kwargs):
        self.prefixo_normalizado = self.prefixo.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.prefixo


class Cupom(ModeloBase):
    objects = CupomQuerySet.as_manager()

    class Origem(models.TextChoices):
        PROMOCIONAL = "promocional", "Promocional"
        CORTESIA = "cortesia", "Cortesia"
        KIT = "kit", "Cupom de kit"

    class ValePara(models.TextChoices):
        INTEIRA_E_MEIA = "inteira_e_meia", "Inteira e Meia"
        SO_INTEIRA = "so_inteira", "Só Inteira"
        SO_MEIA = "so_meia", "Só Meia"

    class Situacao(models.TextChoices):
        """Situação guardada. "Esgotado" é calculado (usos_feitos = limite) porque
        usos podem voltar; "Expirado" é gravado pelo fechamento das vendas."""

        ATIVO = "ativo", "Ativo / Disponível / Enviado"
        DESCONTO_A_DEFINIR = "a_definir", "Desconto a definir"
        PAUSADO = "pausado", "Pausado"
        CANCELADO = "cancelado", "Cancelado"
        EXPIRADO = "expirado", "Expirado"
        FINALIZADO = "finalizado", "Finalizado (substituído, HU-183)"
        SUSPENSO = "suspenso", "Suspenso (parcela do Pix Automático em atraso, HU-184)"

    codigo = models.CharField(max_length=40)
    codigo_normalizado = models.CharField(max_length=40, unique=True, editable=False)
    origem = models.CharField(max_length=12, choices=Origem.choices)
    situacao = models.CharField(max_length=12, choices=Situacao.choices, default=Situacao.ATIVO)
    tipo_desconto = models.CharField(max_length=14, choices=TipoDesconto.choices)
    valor_desconto = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    vale_para = models.CharField(max_length=16, choices=ValePara.choices, default=ValePara.INTEIRA_E_MEIA)
    # Limites (HU-132). Vazio = sem limite.
    limite_usos = models.PositiveIntegerField(null=True, blank=True)
    usos_feitos = models.PositiveIntegerField(default=0)
    # Cupom de lançamento (HU-130): o único que aparece na página pública do evento.
    na_pagina = models.BooleanField(default=False)
    usos_por_cpf = models.PositiveSmallIntegerField(null=True, blank=True)
    min_ingressos_pedido = models.PositiveSmallIntegerField(null=True, blank=True)
    max_ingressos_pedido = models.PositiveSmallIntegerField(null=True, blank=True)
    valido_de = models.DateTimeField(null=True, blank=True)
    valido_ate = models.DateTimeField(null=True, blank=True, help_text="Vazio = até o fim das vendas")
    # Vale para um ou vários eventos da produtora (HU-132) e, opcionalmente, só alguns ingressos.
    eventos = models.ManyToManyField("eventos.Evento", related_name="cupons")
    tipos_ingresso = models.ManyToManyField("ingressos.TipoIngresso", blank=True, related_name="cupons")
    # Cortesia nominal (HU-035).
    destinatario_nome = models.CharField(max_length=150, blank=True)
    destinatario_email = models.EmailField(blank=True)
    enviado_em = models.DateTimeField(null=True, blank=True)
    # Cupom de kit (HU-164): um por item do kit, por kit vendido.
    kit_vendido = models.ForeignKey(
        "pedidos.ItemPedido", on_delete=models.PROTECT, null=True, blank=True, related_name="cupons_gerados"
    )
    item_kit = models.ForeignKey("kits.ItemKit", on_delete=models.PROTECT, null=True, blank=True, related_name="cupons")
    titular = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="cupons_de_kit")
    # Regeração de cupom vazado (HU-183).
    substituido_por = models.OneToOneField("self", on_delete=models.PROTECT, null=True, blank=True, related_name="substitui")
    motivo_regeracao = models.TextField(blank=True)
    regerado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    regerado_em = models.DateTimeField(null=True, blank=True)
    criado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    # Geração em massa (HU-133).
    # Evento incentivado (HU-192): cota do plano de distribuição a que a cortesia pertence (chave da cota).
    cota_incentivo = models.CharField(max_length=40, blank=True)
    lote = models.ForeignKey(LoteCupons, on_delete=models.PROTECT, null=True, blank=True, related_name="cupons")

    class Meta:
        verbose_name_plural = "cupons"
        constraints = [
            models.CheckConstraint(
                condition=Q(limite_usos__isnull=True) | Q(usos_feitos__lte=F("limite_usos")),
                name="cupom_sem_uso_acima_do_limite",
            ),
            models.CheckConstraint(
                condition=Q(tipo_desconto__in=["a_definir", "gratuito"], valor_desconto__isnull=True)
                | (Q(tipo_desconto__in=["percentual", "valor_ingresso", "valor_pedido"]) & Q(valor_desconto__gt=0)),
                name="cupom_desconto_coerente",
            ),
            models.CheckConstraint(
                condition=~Q(tipo_desconto="percentual") | Q(valor_desconto__lte=100), name="cupom_percentual_ate_100"
            ),
            # Cupom de kit: só na Inteira, com kit vendido, item e titular (HU-164).
            models.CheckConstraint(
                condition=~Q(origem="kit")
                | Q(vale_para="so_inteira", kit_vendido__isnull=False, item_kit__isnull=False, titular__isnull=False),
                name="cupom_kit_completo_e_so_inteira",
            ),
            # Só cupom de kit fica com desconto a definir (HU-162).
            models.CheckConstraint(
                condition=Q(origem="kit") | ~Q(tipo_desconto="a_definir"), name="a_definir_so_em_kit"
            ),
            # Cortesia: 100% (gratuito), uso único e nominal (HU-035).
            models.CheckConstraint(
                condition=~Q(origem="cortesia") | Q(tipo_desconto="gratuito", limite_usos=1) & ~Q(destinatario_email=""),
                name="cortesia_gratuita_unica_nominal",
            ),
            models.CheckConstraint(
                condition=Q(valido_ate__isnull=True) | Q(valido_de__isnull=True) | Q(valido_ate__gt=F("valido_de")),
                name="cupom_validade_coerente",
            ),
        ]

    def save(self, *args, **kwargs):
        self.codigo_normalizado = self.codigo.strip().upper()
        super().save(*args, **kwargs)


class FaixaCupom(models.Model):
    """Faixa de desconto dos primeiros usos do cupom (HU-132). Depois de esgotar
    as faixas, cada uso tem o desconto do próprio cupom."""

    cupom = models.ForeignKey(Cupom, on_delete=models.CASCADE, related_name="faixas")
    ordem = models.PositiveSmallIntegerField()
    quantidade = models.PositiveIntegerField(help_text="Usos com este desconto, somando todas as compras")
    tipo_desconto = models.CharField(max_length=14, choices=TipoDesconto.choices)
    valor_desconto = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    class Meta:
        verbose_name = "faixa de desconto do cupom"
        ordering = ["cupom", "ordem"]
        constraints = [
            models.UniqueConstraint(fields=["cupom", "ordem"], name="faixa_ordem_unica"),
            models.CheckConstraint(condition=Q(quantidade__gt=0), name="faixa_quantidade_positiva"),
            # Faixa é por ingresso: gratuito, percentual ou valor por ingresso.
            models.CheckConstraint(
                condition=Q(tipo_desconto="gratuito", valor_desconto__isnull=True)
                | (Q(tipo_desconto__in=["percentual", "valor_ingresso"]) & Q(valor_desconto__gt=0)),
                name="faixa_desconto_coerente",
            ),
            models.CheckConstraint(
                condition=~Q(tipo_desconto="percentual") | Q(valor_desconto__lte=100), name="faixa_percentual_ate_100"
            ),
        ]


class UsoCupom(ModeloBase):
    """Cada uso de cupom: reservado no pedido, confirmado no pagamento, devolvido
    na expiração, no cancelamento ou no reembolso com a venda aberta (HU-082)."""

    class Situacao(models.TextChoices):
        RESERVADO = "reservado", "Reservado (pedido aguardando pagamento)"
        CONFIRMADO = "confirmado", "Confirmado"
        DEVOLVIDO = "devolvido", "Devolvido"

    cupom = models.ForeignKey(Cupom, on_delete=models.PROTECT, related_name="usos")
    pedido = models.ForeignKey("pedidos.Pedido", on_delete=models.PROTECT, related_name="usos_cupom")
    # Vazio quando o desconto é por pedido.
    item = models.ForeignKey("pedidos.ItemPedido", on_delete=models.PROTECT, null=True, blank=True, related_name="usos_cupom")
    usuario = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+", help_text="Quem comprou")
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.RESERVADO)
    valor_desconto = models.DecimalField(max_digits=12, decimal_places=2)
    # Faixa usada; vazio = desconto do próprio cupom. Uso devolvido libera a vaga.
    faixa = models.ForeignKey(FaixaCupom, on_delete=models.PROTECT, null=True, blank=True, related_name="usos")
    devolvido_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "uso de cupom"
        constraints = [
            # Cada ingresso recebe no máximo um cupom; o pedido pode ter cupons
            # diferentes em ingressos diferentes (HU-052, HU-132, HU-164).
            models.UniqueConstraint(
                fields=["item"], condition=~Q(situacao="devolvido"), name="um_cupom_ativo_por_ingresso"
            ),
        ]
        indexes = [models.Index(fields=["cupom", "faixa", "situacao"], name="uso_cupom_por_faixa")]
