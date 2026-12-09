"""Kits de ingressos — EP14 (HU-160, 161, 162, 163, 167, 168, 181, 182).

O kit é do evento e é vendido como um item de pedido (pedidos.ItemPedido com
tipo = kit), um item por kit comprado. Cada item do kit gera um cupom por kit
vendido (cupons.Cupom com origem = kit), criado na confirmação do pagamento.
Não existe lote: outra condição = outro kit (HU-160).
"""
from django.db import models
from django.db.models import F, Q

from comum.models import CadastroBase, Dinheiro, ModeloBase, TipoDesconto


class Kit(CadastroBase):
    """Kit vendido na página do evento; sempre público e sem taxa de conveniência (HU-160).

    Com vendas, só o nome muda (HU-160): a regra fica no serviço de edição.
    """

    evento = models.ForeignKey("eventos.Evento", on_delete=models.PROTECT, related_name="kits")
    descricao = models.TextField(blank=True)
    preco = Dinheiro()
    quantidade_disponivel = models.PositiveIntegerField()
    # Contador de kits reservados + vendidos (inclui os emitidos sem cobrança, HU-035).
    ocupados = models.PositiveIntegerField(default=0)
    # Período próprio do kit dentro da venda de kits do evento (HU-160, HU-181). Vazio = segue a janela.
    venda_inicio = models.DateTimeField(null=True, blank=True)
    venda_fim = models.DateTimeField(null=True, blank=True)
    pausado = models.BooleanField(default=False)
    prefixo_codigo = models.CharField(max_length=12, help_text="Ex.: EXPR26 → EXPR26-G4T7K (HU-164)")
    duplicado_de = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["evento", "nome_normalizado"], name="kit_nome_unico_no_evento"),
            models.CheckConstraint(condition=Q(preco__gte=0), name="kit_preco_nao_negativo"),
            models.CheckConstraint(condition=Q(ocupados__lte=F("quantidade_disponivel")), name="kit_sem_venda_acima_do_estoque"),
            models.CheckConstraint(
                condition=Q(venda_fim__isnull=True) | Q(venda_inicio__isnull=True) | Q(venda_fim__gt=F("venda_inicio")),
                name="kit_periodo_venda_valido",
            ),
        ]


class ItemKit(ModeloBase):
    """Cada item gera um cupom por kit vendido, com usos, desconto e validade (HU-161)."""

    class Validade(models.TextChoices):
        ATE = "ate", "Até a data"
        ENTRE = "entre", "De … a …"
        A_PARTIR = "a_partir", "A partir da data"
        SEM_PRAZO = "sem_prazo", "Sem prazo (até o fim das vendas)"

    kit = models.ForeignKey(Kit, on_delete=models.CASCADE, related_name="itens")
    ordem = models.PositiveSmallIntegerField(default=0)
    usos = models.PositiveIntegerField(null=True, blank=True, help_text="Vazio = ilimitado; cada uso = 1 Inteira")
    tipo_desconto = models.CharField(
        max_length=14,
        choices=[(c.value, c.label) for c in (TipoDesconto.PERCENTUAL, TipoDesconto.VALOR_POR_INGRESSO, TipoDesconto.A_DEFINIR)],
    )
    valor_desconto = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    desconto_extra = models.BooleanField(default=False, help_text="Cupom adicional fora da quantidade do kit")
    validade = models.CharField(max_length=10, choices=Validade.choices, default=Validade.SEM_PRAZO)
    valido_de = models.DateTimeField(null=True, blank=True)
    valido_ate = models.DateTimeField(null=True, blank=True)
    # Desconto a definir informado depois (HU-162).
    desconto_definido_em = models.DateTimeField(null=True, blank=True)
    desconto_definido_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")

    class Meta:
        verbose_name = "item do kit"
        ordering = ["kit", "ordem"]
        constraints = [
            models.CheckConstraint(
                condition=Q(tipo_desconto="a_definir", valor_desconto__isnull=True)
                | (~Q(tipo_desconto="a_definir") & Q(valor_desconto__gt=0)),
                name="item_kit_desconto_coerente",
            ),
            models.CheckConstraint(
                condition=~Q(tipo_desconto="percentual") | Q(valor_desconto__lte=100), name="item_kit_percentual_ate_100"
            ),
            models.CheckConstraint(condition=Q(usos__isnull=True) | Q(usos__gt=0), name="item_kit_usos_positivos"),
            models.CheckConstraint(
                condition=Q(valido_ate__isnull=True) | Q(valido_de__isnull=True) | Q(valido_ate__gt=F("valido_de")),
                name="item_kit_validade_coerente",
            ),
        ]
