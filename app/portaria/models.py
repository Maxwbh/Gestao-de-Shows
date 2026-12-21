"""Portaria e check-in — EP08 e HU-176 (HU-070, 071, 074, 075, 176)."""
from django.db import models

from comum.models import ModeloBase


class AcessoPortaria(ModeloBase):
    """Quem trabalha na portaria do evento; termina 24 h depois do fim (HU-176)."""

    evento = models.ForeignKey("eventos.Evento", on_delete=models.CASCADE, related_name="acessos_portaria")
    usuario = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="acessos_portaria")
    portao = models.CharField(max_length=40, blank=True, help_text="Portões: Release 2")
    valido_ate = models.DateTimeField()
    revogado_em = models.DateTimeField(null=True, blank=True)
    revogado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")

    class Meta:
        verbose_name = "acesso à portaria"
        constraints = [models.UniqueConstraint(fields=["evento", "usuario"], name="acesso_portaria_unico")]


class Leitor(ModeloBase):
    """Aparelho identificado que registra entradas ("Leitor 1") (HU-070)."""

    evento = models.ForeignKey("eventos.Evento", on_delete=models.CASCADE, related_name="leitores")
    nome = models.CharField(max_length=40)
    identificador_aparelho = models.CharField(max_length=80)

    class Meta:
        verbose_name_plural = "leitores"
        constraints = [
            models.UniqueConstraint(fields=["evento", "identificador_aparelho"], name="leitor_aparelho_unico"),
            models.UniqueConstraint(fields=["evento", "nome"], name="leitor_nome_unico"),
        ]


class Origem(models.TextChoices):
    QR = "qr", "Leitura do QR"
    BUSCA_MANUAL = "busca", "Busca manual"
    BILHETERIA = "bilhet", "Venda na bilheteria"


class Entrada(models.Model):
    """Um ingresso = uma entrada (HU-070). O OneToOne garante, no banco, que duas
    leituras simultâneas registrem só a primeira."""

    ingresso = models.OneToOneField("pedidos.Ingresso", on_delete=models.PROTECT, related_name="entrada")
    sessao = models.ForeignKey("eventos.Sessao", on_delete=models.PROTECT, related_name="entradas")
    leitor = models.ForeignKey(Leitor, on_delete=models.PROTECT, related_name="entradas")
    operador = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+")
    origem = models.CharField(max_length=6, choices=Origem.choices)
    # Meia: quem conferiu o documento e quando; nada é anexado (HU-074).
    documento_conferido = models.BooleanField(default=False)
    registrada_em = models.DateTimeField(auto_now_add=True)
    # Identificador da leitura no aparelho: após falha de conexão, a consulta
    # devolve "Entrada confirmada" para a mesma leitura (HU-070).
    chave_leitura = models.CharField(max_length=64, unique=True)

    class Meta:
        indexes = [models.Index(fields=["sessao", "registrada_em"])]


class Ocorrencia(models.Model):
    """Recusas e falhas por sessão (HU-070, 074, 176). Não somam na presença (HU-075).
    O modo de teste não grava aqui (HU-176)."""

    class Motivo(models.TextChoices):
        OUTRA_SESSAO = "outra_sessao", "Ingresso de outra sessão"
        OUTRO_EVENTO = "outro_evento", "Ingresso de outro evento"
        JA_UTILIZADO = "ja_utilizado", "Já utilizado"
        CANCELADO = "cancelado", "Cancelado"
        INVALIDO = "invalido", "QR inválido"
        MEIA_RECUSADA = "meia_recusada", "Meia recusada na conferência"
        FALHA_CONEXAO = "falha_conexao", "Falha de conexão"

    sessao = models.ForeignKey("eventos.Sessao", on_delete=models.PROTECT, related_name="ocorrencias")
    ingresso = models.ForeignKey("pedidos.Ingresso", on_delete=models.PROTECT, null=True, blank=True, related_name="ocorrencias")
    codigo_lido = models.CharField(max_length=200, blank=True)
    motivo = models.CharField(max_length=16, choices=Motivo.choices)
    detalhe = models.CharField(max_length=200, blank=True)
    leitor = models.ForeignKey(Leitor, on_delete=models.PROTECT, null=True, blank=True, related_name="ocorrencias")
    operador = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+")
    origem = models.CharField(max_length=6, choices=Origem.choices)
    ocorrida_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "ocorrência"
        indexes = [models.Index(fields=["sessao", "ocorrida_em"])]


class EntradaDesfeita(models.Model):
    """Entrada desfeita por engano (HU-077): cópia da entrada original, quem desfez, quando e o motivo.

    A ``Entrada`` sai (um ingresso = uma entrada, OneToOne) e o ingresso volta a disponível;
    o histórico fica aqui e na auditoria. Uma nova leitura valida o ingresso de novo.
    """

    ingresso = models.ForeignKey("pedidos.Ingresso", on_delete=models.PROTECT, related_name="entradas_desfeitas")
    sessao = models.ForeignKey("eventos.Sessao", on_delete=models.PROTECT, related_name="entradas_desfeitas")
    leitor = models.ForeignKey(Leitor, on_delete=models.PROTECT, related_name="+")
    operador = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+")
    origem = models.CharField(max_length=6, choices=Origem.choices)
    documento_conferido = models.BooleanField(default=False)
    registrada_em = models.DateTimeField()
    chave_leitura = models.CharField(max_length=64)
    desfeita_em = models.DateTimeField()
    desfeita_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+")
    motivo = models.TextField()

    class Meta:
        verbose_name = "entrada desfeita"
        verbose_name_plural = "entradas desfeitas"
        indexes = [models.Index(fields=["sessao", "desfeita_em"])]
