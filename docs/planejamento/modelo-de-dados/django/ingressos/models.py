"""Tipos de ingresso do evento e estoque por sessão — EP04 (HU-030, 032, 144).

No MVP cada evento tem 1 ingresso do espetáculo (sem setor, em qualquer
lugar), vendido como Inteira ou Meia. Não existe lote (HU-031 removida).
"""
from django.db import models
from django.db.models import F, Q

from comum.models import Dinheiro, ModeloBase, Percentual


class TipoIngresso(ModeloBase):
    """O "ingresso" que o produtor cadastra no evento (T04, HU-030)."""

    class RegraMeia(models.TextChoices):
        PERCENTUAL = "percentual", "% da inteira"
        VALOR_FIXO = "valor_fixo", "Valor fixo"

    evento = models.ForeignKey("eventos.Evento", on_delete=models.CASCADE, related_name="tipos_ingresso")
    nome = models.CharField(max_length=120)
    descricao = models.CharField(max_length=300, blank=True)
    preco_inteira = Dinheiro(help_text="0,00 = gratuito")
    # Limite extra deste ingresso em cada sessão; vazio = até a capacidade do evento no local da sessão (EventoLocal).
    quantidade_por_sessao = models.PositiveIntegerField(null=True, blank=True)
    limite_por_pedido = models.PositiveSmallIntegerField(default=6)
    # Vazio = segue a janela da venda de ingressos (HU-181).
    venda_inicio = models.DateTimeField(null=True, blank=True)
    venda_fim = models.DateTimeField(null=True, blank=True)
    visivel = models.BooleanField(default=True)
    ordem = models.PositiveSmallIntegerField(default=0)
    ativo = models.BooleanField(default=True)
    # Meia-entrada configurável por evento (HU-032).
    tem_meia = models.BooleanField(default=False)
    meia_regra = models.CharField(max_length=12, choices=RegraMeia.choices, default=RegraMeia.PERCENTUAL)
    meia_percentual = Percentual(default=50)
    meia_valor = Dinheiro(null=True, blank=True)
    max_meias_por_sessao = models.PositiveIntegerField(null=True, blank=True, help_text="Vazio = sem limite")
    tipos_entrada = models.ManyToManyField(
        "cadastros.TipoEntrada", through="TipoIngressoEntrada", related_name="tipos_ingresso"
    )

    class Meta:
        verbose_name = "tipo de ingresso"
        ordering = ["evento", "ordem"]
        constraints = [
            models.CheckConstraint(condition=Q(preco_inteira__gte=0), name="preco_inteira_nao_negativo"),
            models.CheckConstraint(condition=Q(limite_por_pedido__gte=1), name="limite_por_pedido_minimo"),
            models.CheckConstraint(
                condition=Q(venda_fim__isnull=True) | Q(venda_inicio__isnull=True) | Q(venda_fim__gt=F("venda_inicio")),
                name="tipo_ingresso_periodo_valido",
            ),
        ]


class TipoIngressoEntrada(models.Model):
    """Tipos de entrada aceitos no ingresso: Inteira e os tipos de meia (HU-032, HU-171)."""

    tipo_ingresso = models.ForeignKey(TipoIngresso, on_delete=models.CASCADE)
    tipo_entrada = models.ForeignKey("cadastros.TipoEntrada", on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["tipo_ingresso", "tipo_entrada"], name="tipo_entrada_unico_no_ingresso")
        ]


class EstoqueSessao(models.Model):
    """Contadores do tipo de ingresso em cada sessão (reservas vigentes + vendidos).

    ``meias_ocupadas`` conta só as meias com ``conta_no_maximo_meias`` (idoso fica
    fora, HU-032). Baixa condicional e atômica, como em Sessao.ocupados.
    """

    tipo_ingresso = models.ForeignKey(TipoIngresso, on_delete=models.CASCADE, related_name="estoques")
    sessao = models.ForeignKey("eventos.Sessao", on_delete=models.CASCADE, related_name="estoques")
    ocupados = models.PositiveIntegerField(default=0)
    meias_ocupadas = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "estoque da sessão"
        constraints = [
            models.UniqueConstraint(fields=["tipo_ingresso", "sessao"], name="estoque_unico"),
            models.CheckConstraint(condition=Q(meias_ocupadas__lte=F("ocupados")), name="meias_dentro_do_total"),
        ]
