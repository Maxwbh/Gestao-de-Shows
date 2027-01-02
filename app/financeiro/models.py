"""Reembolsos, chargebacks e conciliação — EP09 (HU-018, 063, 082, 083, 084, 121).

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


class Chargeback(ModeloBase):
    """Contestação do cartão registrada pelo Financeiro (HU-084).

    A Cobranca-API não avisa contestação: o banco avisa a produtora, e o Financeiro registra aqui.
    Registrar bloqueia o pedido (situação ``chargeback``, fora do caixa), cancela os ingressos sem
    entrada e os cupons do kit. ``bloqueados`` guarda o que foi bloqueado, para reverter se a
    contestação for ganha. Perdida, os lugares dos ingressos bloqueados voltam à venda.
    """

    class Situacao(models.TextChoices):
        ABERTO = "aberto", "Em contestação"
        GANHO = "ganho", "Contestação ganha (revertido)"
        PERDIDO = "perdido", "Contestação perdida"

    pedido = models.ForeignKey("pedidos.Pedido", on_delete=models.PROTECT, related_name="chargebacks")
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.ABERTO)
    valor = Dinheiro(help_text="Valor contestado, como o banco informou")
    avisado_em = models.DateField(help_text="Quando o banco avisou")
    motivo = models.TextField(help_text="Motivo ou código informado pelo banco")
    situacao_pedido_antes = models.CharField(max_length=20)
    bloqueados = models.JSONField(default=dict)
    registrado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+")
    decidido_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    decidido_em = models.DateTimeField(null=True, blank=True)
    nota_decisao = models.TextField(blank=True)

    class Meta:
        ordering = ["-criado_em"]
        constraints = [
            models.UniqueConstraint(fields=["pedido"], condition=Q(situacao="aberto"), name="um_chargeback_aberto_por_pedido"),
            models.CheckConstraint(condition=Q(valor__gt=0), name="chargeback_valor_positivo"),
        ]


class Conciliacao(ModeloBase):
    """Uma conferência pedido × banco num período (HU-083). Sem usuário = a automática do dia."""

    de = models.DateField()
    ate = models.DateField()
    executada_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    conferidas = models.PositiveIntegerField(default=0, help_text="Cobranças consultadas na Cobranca-API")
    recebidos = models.PositiveIntegerField(default=0, help_text="Pix recebidos no período")
    novas = models.PositiveIntegerField(default=0, help_text="Divergências novas")
    # 3.4ª revisão de UX: o resultado diz quantas conferem, quantas diferem e quantas ficaram sem resposta,
    # e quantas divergências seguem abertas depois desta conferência ("88 conferem · 1 diferença · 1 sem resposta").
    diferencas = models.PositiveIntegerField(default=0, help_text="Cobranças que o banco respondeu diferente")
    sem_resposta = models.PositiveIntegerField(default=0, help_text="Cobranças que o banco não respondeu")
    abertas = models.PositiveIntegerField(default=0, help_text="Divergências abertas depois desta conferência")
    erro = models.TextField(blank=True)

    @property
    def conferem(self):
        return max(self.conferidas - self.diferencas, 0)

    @property
    def resumo(self):
        """Ex.: "88 conferem · 1 diferença · 1 sem resposta"."""
        partes = [f"{self.conferem} conferem" if self.conferem != 1 else "1 confere"]
        partes.append(f"{self.diferencas} diferença" + ("s" if self.diferencas != 1 else ""))
        partes.append(f"{self.sem_resposta} sem resposta")
        return " · ".join(partes)

    class Meta:
        ordering = ["-criado_em"]


class Divergencia(ModeloBase):
    """Diferença entre o sistema e o banco. Fica aberta até alguém resolver ou a conferência seguinte bater."""

    class Tipo(models.TextChoices):
        PAGO_NO_BANCO = "pago_no_banco", "Pago no banco, sem confirmação no sistema"
        NAO_PAGO_NO_BANCO = "nao_pago_no_banco", "Confirmado no sistema, sem pagamento no banco"
        VALOR = "valor", "Valor pago diferente"
        SEM_PEDIDO = "sem_pedido", "Pix recebido sem pedido"
        NAO_CONSULTADO = "nao_consultado", "Não foi possível consultar no banco"

    conciliacao = models.ForeignKey(Conciliacao, on_delete=models.CASCADE, related_name="divergencias")
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    cobranca = models.ForeignKey("pagamentos.Cobranca", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    pedido = models.ForeignKey("pedidos.Pedido", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    identificador = models.CharField(max_length=80, help_text="txid, id do link ou endToEndId")
    valor_sistema = Dinheiro(null=True, blank=True)
    valor_banco = Dinheiro(null=True, blank=True)
    detalhe = models.CharField(max_length=300, blank=True)
    resolvida_em = models.DateTimeField(null=True, blank=True)
    resolvida_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    nota = models.TextField(blank=True)

    class Meta:
        ordering = ["-criado_em"]
        constraints = [models.UniqueConstraint(fields=["tipo", "identificador"], condition=Q(resolvida_em__isnull=True),
                                               name="uma_divergencia_aberta_por_item")]
