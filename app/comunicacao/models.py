"""Modelos de e-mail, comunicações agendadas e log de envio — HU-091, 122, 173."""
from django.db import models
from django.db.models import Q

from comum.models import ModeloBase


class ModeloEmail(ModeloBase):
    """Modelos editáveis; os de sistema não são excluídos (HU-173)."""

    class Codigo(models.TextChoices):
        CONFIRMACAO_PEDIDO = "confirmacao_pedido", "Confirmação do pedido com ingresso"
        RESUMO_PEDIDO = "resumo_pedido", "Resumo do pedido confirmado (comprador)"
        AGUARDANDO_PAGAMENTO = "aguardando_pagamento", "Aguardando pagamento"
        PIX_EXPIRADO = "pix_expirado", "Pix expirado"
        BOLETO_EMITIDO = "boleto_emitido", "Boleto emitido (Release 2)"
        LEMBRETE_EVENTO = "lembrete_evento", "Lembrete antes do evento"
        EVENTO_ADIADO = "evento_adiado", "Evento adiado"
        EVENTO_CANCELADO = "evento_cancelado", "Evento cancelado"
        REEMBOLSO_SOLICITADO = "reembolso_solicitado", "Reembolso em análise"
        REEMBOLSO_RECUSADO = "reembolso_recusado", "Reembolso recusado"
        REEMBOLSO_CONCLUIDO = "reembolso_concluido", "Reembolso concluído"
        CUPONS_DO_KIT = "cupons_kit", "Cupons do kit"
        DESCONTO_KIT_DEFINIDO = "desconto_kit_definido", "Desconto de kit definido"
        CUPOM_REGERADO = "cupom_regerado", "Cupom de kit substituído"
        DATA_LOCAL_DEFINIDOS = "data_local_definidos", "Data e local definidos (titulares de kit)"
        VENDA_INGRESSOS_ABERTA = "venda_ingressos_aberta", "Venda de ingressos aberta (titulares de kit)"
        LEMBRETE_USOS_KIT = "lembrete_usos_kit", "Lembrete de usos restantes do kit"
        DESCONTO_PENDENTE = "desconto_pendente", "Lembrete de desconto de kit a definir (produtora)"
        PARCELA_EM_ATRASO = "parcela_atraso", "Parcela do Pix Automático em atraso"
        CORTESIA = "cortesia", "Cortesia"
        CONVITE_EQUIPE = "convite_equipe", "Acesso à equipe"
        PRAZO_PRESTACAO = "prazo_prestacao", "Prazo da prestação de contas (incentivo)"
        PERSONALIZADO = "personalizado", "Personalizado"

    codigo = models.CharField(max_length=30, choices=Codigo.choices)
    nome = models.CharField(max_length=120)
    assunto = models.CharField(max_length=200)
    corpo = models.TextField(help_text="Variáveis entre chaves: {nome}, {evento}, {link_ingresso}…")
    corpo_padrao = models.TextField(blank=True, help_text="Para 'Restaurar texto padrão'")
    sistema = models.BooleanField(default=False)
    ativo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "modelo de e-mail"
        constraints = [
            models.UniqueConstraint(fields=["codigo"], condition=~Q(codigo="personalizado"), name="um_modelo_por_codigo_de_sistema")
        ]


class ComunicacaoAgendada(ModeloBase):
    """E-mails automáticos do evento: após a compra, X dias/horas antes, após (HU-091)."""

    class Gatilho(models.TextChoices):
        APOS_COMPRA = "apos_compra", "Após a compra"
        DIAS_ANTES = "dias_antes", "Dias antes da sessão"
        HORAS_ANTES = "horas_antes", "Horas antes da sessão"
        APOS_EVENTO = "apos_evento", "Após o evento"

    evento = models.ForeignKey("eventos.Evento", on_delete=models.CASCADE, related_name="comunicacoes")
    modelo = models.ForeignKey(ModeloEmail, on_delete=models.PROTECT, related_name="+")
    gatilho = models.CharField(max_length=12, choices=Gatilho.choices)
    deslocamento = models.PositiveSmallIntegerField(default=0, help_text="X dias ou X horas")
    ativa = models.BooleanField(default=True)


class EnvioEmail(models.Model):
    """Log de envio por destinatário (HU-091, HU-173), com reprocessamento (HU-122)."""

    class Situacao(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        ENVIADO = "enviado", "Enviado"
        FALHOU = "falhou", "Falhou"
        # O destinatário foi corrigido depois da falha: a tentativa antiga não vai mais (nem ao endereço antigo).
        CANCELADO = "cancelado", "Cancelado (destinatário corrigido)"

    modelo = models.ForeignKey(ModeloEmail, on_delete=models.PROTECT, related_name="envios")
    destinatario_email = models.EmailField()
    usuario = models.ForeignKey("contas.Usuario", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    evento = models.ForeignKey("eventos.Evento", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    pedido = models.ForeignKey("pedidos.Pedido", on_delete=models.SET_NULL, null=True, blank=True, related_name="envios")
    ingresso = models.ForeignKey("pedidos.Ingresso", on_delete=models.SET_NULL, null=True, blank=True, related_name="envios")
    assunto = models.CharField(max_length=200)
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.PENDENTE)
    tentativas = models.PositiveSmallIntegerField(default=0)
    erro = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    enviado_em = models.DateTimeField(null=True, blank=True)
    # Evita mandar duas vezes o mesmo lembrete (ex.: "lembrete_usos_kit:cupom:123:7d").
    chave_idempotencia = models.CharField(max_length=120, unique=True)

    class Meta:
        verbose_name = "envio de e-mail"
        indexes = [models.Index(fields=["situacao", "criado_em"])]
