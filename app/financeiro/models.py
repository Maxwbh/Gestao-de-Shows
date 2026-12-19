"""Reembolsos — EP09 (HU-018, 063, 082, 121).

Painel financeiro, recebimentos e caixa dos kits (HU-080, 081, 182) são
consultas sobre pedidos, cobranças e reembolsos: não têm tabela própria.
"""
from django.db import models
from django.db.models import Q

from comum.models import Dinheiro, ModeloBase


class Reembolso(ModeloBase):
    class Origem(models.TextChoices):
        COMPRADOR = "comprador", "Pedido do comprador"
        ADIAMENTO = "adiamento", "Adiamento"
        CANCELAMENTO_EVENTO = "cancelamento", "Cancelamento do evento"
        MANUAL = "manual", "Manual"
        PAGO_APOS_EXPIRAR = "pago_apos_expirar", "Pagamento após expirar (HU-121)"

    class Situacao(models.TextChoices):
        SOLICITADO = "solicitado", "Solicitado"
        APROVADO = "aprovado", "Aprovado"
        EM_PROCESSAMENTO = "processando", "Em processamento"
        FAZER_NO_BANCO = "fazer_no_banco", "Fazer no banco (cartão)"
        CONCLUIDO = "concluido", "Concluído"
        RECUSADO = "recusado", "Recusado"
        FALHOU = "falhou", "Falhou"

    pedido = models.ForeignKey("pedidos.Pedido", on_delete=models.PROTECT, related_name="reembolsos")
    origem = models.CharField(max_length=20, choices=Origem.choices)
    situacao = models.CharField(max_length=16, choices=Situacao.choices, default=Situacao.SOLICITADO)
    total = models.BooleanField(default=True, help_text="Falso = parcial, por ingresso")
    valor = Dinheiro()
    # Arrependimento em 7 dias (CDC art. 49) (HU-063).
    dentro_do_arrependimento = models.BooleanField(default=False)
    motivo = models.TextField(blank=True, help_text="Motivo dado por quem pediu (comprador ou equipe)")
    tentativas = models.PositiveSmallIntegerField(default=0, help_text="Devoluções do Pix pedidas à Cobranca-API")
    solicitado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    decidido_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    decidido_em = models.DateTimeField(null=True, blank=True)
    motivo_recusa = models.TextField(blank=True)
    id_externo = models.CharField(max_length=80, blank=True, help_text="Devolução do Pix na Cobranca-API")
    comprovante = models.FileField(upload_to="reembolsos/", blank=True, help_text="Cartão feito no banco")
    concluido_em = models.DateTimeField(null=True, blank=True)
    erro = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(valor__gte=0), name="reembolso_valor_nao_negativo"),
            models.CheckConstraint(condition=~Q(situacao="recusado") | ~Q(motivo_recusa=""), name="recusa_exige_motivo"),
        ]


class ItemReembolso(models.Model):
    """Ingressos (ou kits) devolvidos. O ingresso é cancelado e volta à venda; o uso
    do cupom de kit volta se a venda de ingressos ainda estiver aberta (HU-082)."""

    reembolso = models.ForeignKey(Reembolso, on_delete=models.CASCADE, related_name="itens")
    item = models.ForeignKey("pedidos.ItemPedido", on_delete=models.PROTECT, related_name="reembolsos")
    valor = Dinheiro()
    uso_cupom_devolvido = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["reembolso", "item"], name="item_unico_no_reembolso")]
