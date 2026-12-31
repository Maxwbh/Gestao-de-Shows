"""Auditoria e LGPD — EP12 e HU-180 (HU-001, 066, 113, 114, 180)."""
from django.db import models

from comum.models import ModeloBase


class RegistroAuditoria(models.Model):
    """Quem fez o quê; ninguém edita nem apaga; guardar 5 anos (HU-113).

    No PostgreSQL, o usuário da aplicação recebe só INSERT e SELECT nesta tabela
    (REVOKE UPDATE, DELETE), além de trigger que recusa alteração.
    """

    em = models.DateTimeField(auto_now_add=True, db_index=True)
    usuario = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+",
                                help_text="Vazio = ação automática")
    acao = models.CharField(max_length=60, db_index=True, help_text="Ex.: evento.publicar, kit.regerar_cupom")
    objeto_tipo = models.CharField(max_length=60)
    objeto_id = models.CharField(max_length=40)
    evento = models.ForeignKey("eventos.Evento", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    antes = models.JSONField(null=True, blank=True)
    depois = models.JSONField(null=True, blank=True)
    motivo = models.TextField(blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = "registro de auditoria"
        indexes = [models.Index(fields=["objeto_tipo", "objeto_id"])]


class Consentimento(models.Model):
    """Aceite dos termos e consentimento de marketing, separados (HU-001, HU-114)."""

    class Tipo(models.TextChoices):
        TERMOS_DE_USO = "termos", "Termos de Uso"
        PRIVACIDADE = "privacidade", "Política de Privacidade"
        MARKETING_EMAIL = "marketing_email", "Novidades por e-mail"

    usuario = models.ForeignKey("contas.Usuario", on_delete=models.CASCADE, related_name="consentimentos")
    tipo = models.CharField(max_length=16, choices=Tipo.choices)
    versao = models.ForeignKey("cadastros.VersaoTextoLegal", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    concedido = models.BooleanField()
    em = models.DateTimeField(auto_now_add=True)
    ip = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["usuario", "tipo", "em"])]


class SolicitacaoPrivacidade(ModeloBase):
    """Pedidos de titulares (HU-066, HU-180). Exclusão e anonimização ficam para o
    futuro (usuário, 09/12/2026): o pedido é registrado e tratado fora do sistema."""

    class Tipo(models.TextChoices):
        EXPORTACAO = "exportacao", "Exportar dados"
        EXCLUSAO = "exclusao", "Excluir conta (registrada; tratada fora do sistema)"
        CORRECAO = "correcao", "Corrigir dados"
        ACESSO = "acesso", "Acesso / confirmação de tratamento"

    class Situacao(models.TextChoices):
        ABERTA = "aberta", "Aberta"
        IDENTIDADE_CONFIRMADA = "identidade_ok", "Identidade confirmada"
        AGUARDANDO_EVENTO = "aguardando_evento", "Aguardando o fim do evento (ingresso válido)"
        CONCLUIDA = "concluida", "Concluída"
        RECUSADA = "recusada", "Recusada"

    protocolo = models.CharField(max_length=20, unique=True)
    tipo = models.CharField(max_length=12, choices=Tipo.choices)
    titular = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="solicitacoes_privacidade")
    solicitante_nome = models.CharField(max_length=150)
    solicitante_email = models.EmailField()
    responsavel = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    situacao = models.CharField(max_length=20, choices=Situacao.choices, default=Situacao.ABERTA)
    identidade_confirmada_em = models.DateTimeField(null=True, blank=True)
    executar_apos = models.DateTimeField(null=True, blank=True, help_text="Exclusão adiada até depois do evento")
    arquivo_exportacao = models.FileField(upload_to="lgpd/", blank=True, help_text="JSON e CSV")
    link_expira_em = models.DateTimeField(null=True, blank=True, help_text="24 h")
    resultado = models.TextField(blank=True)
    retencao = models.TextField(blank=True, help_text="O que fica guardado pelo prazo legal")
    encerrada_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "solicitação de privacidade"
        verbose_name_plural = "solicitações de privacidade"


class HistoricoSolicitacao(models.Model):
    solicitacao = models.ForeignKey(SolicitacaoPrivacidade, on_delete=models.CASCADE, related_name="historico")
    acao = models.CharField(max_length=80)
    usuario = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    em = models.DateTimeField(auto_now_add=True)
    detalhe = models.TextField(blank=True)
