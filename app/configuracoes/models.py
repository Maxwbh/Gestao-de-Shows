"""Configurações da produtora — S01, S02, S03 (HU-003, 007, 055, 112).

A instalação tem uma única produtora (HU-003): as três tabelas são de linha
única (id = 1), garantido por CheckConstraint.
"""
from django.db import models
from django.db.models import F, Q

from comum.models import Dinheiro, EnderecoMixin, ModeloBase, Percentual, TextoCifrado


class LinhaUnica(ModeloBase):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)

    class Meta:
        abstract = True


class Produtora(LinhaUnica, EnderecoMixin):
    """Dados da produtora (HU-003). O produto não cobra taxa de conveniência (usuário, 11/12/2026)."""

    razao_social = models.CharField(max_length=160)
    nome_fantasia = models.CharField(max_length=120)
    cnpj = models.CharField(max_length=14, unique=True, help_text="Plano e em maiúsculas: numérico ou alfanumérico (IN RFB 2.229/2024)")
    inscricao_municipal = models.CharField(max_length=30, blank=True)
    email_contato = models.EmailField(help_text="Recebe cópia de avisos críticos")
    telefone = models.CharField(max_length=20, blank=True)
    site = models.URLField(blank=True)
    redes_sociais = models.JSONField(default=dict, blank=True)
    logo = models.FileField(upload_to="produtora/", blank=True, help_text="PNG/SVG até 1 MB")
    cor_destaque = models.CharField(max_length=7, blank=True, help_text="#RRGGBB")

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(id=1), name="produtora_linha_unica"),
            models.CheckConstraint(condition=Q(cnpj__regex=r"^[A-Z0-9]{12}[0-9]{2}$"), name="cnpj_formato"),
        ]


class RegrasVenda(LinhaUnica):
    """Regras padrão de venda (HU-112). O evento herda e pode mudar o que for permitido."""

    reserva_minutos = models.PositiveSmallIntegerField(
        default=5, choices=[(5, "5 min"), (10, "10 min"), (15, "15 min"), (30, "30 min")]
    )
    prazo_pagamento_minutos = models.PositiveSmallIntegerField(
        default=15, choices=[(10, "10 min"), (15, "15 min"), (30, "30 min")]
    )
    limite_ingressos_por_pedido = models.PositiveSmallIntegerField(default=6)
    prazo_arrependimento_dias = models.PositiveSmallIntegerField(default=7)
    # Política de cancelamento (HU-063): dentro do arrependimento e até tantas horas antes da
    # sessão, o reembolso é automático; fora disso, o pedido vai para análise (HU-082).
    cancelamento_ate_horas_antes = models.PositiveSmallIntegerField(default=48)
    cupons_por_pedido = models.PositiveSmallIntegerField(
        default=1, help_text="Cupons promocionais por pedido (HU-132). Cupom de kit segue a HU-164."
    )
    # Correção de nome e e-mail do participante pelo comprador (HU-061): quantas vezes por ingresso
    # e até quantas horas antes da sessão. 0 correções desliga.
    correcoes_por_ingresso = models.PositiveSmallIntegerField(default=1)
    correcao_ate_horas_antes = models.PositiveSmallIntegerField(default=24)

    class Meta:
        verbose_name_plural = "regras de venda"
        constraints = [
            models.CheckConstraint(condition=Q(id=1), name="regras_venda_linha_unica"),
            models.CheckConstraint(condition=Q(prazo_arrependimento_dias__gte=7), name="arrependimento_minimo_cdc"),
        ]


class ContaRecebimento(LinhaUnica):
    """Conta de recebimento no banco único, via Cobranca-API caminho On (HU-007).

    Client secret, chave e certificado NUNCA ficam aqui: só o token opaco
    ``bapi_…`` devolvido pela Cobranca-API e os metadados do certificado.
    """

    class Banco(models.TextChoices):
        C6 = "c6", "C6 Bank"
        SICOOB = "sicoob", "Sicoob"
        INTER = "inter", "Inter"
        ITAU = "itau", "Itaú"

    class Ambiente(models.TextChoices):
        SANDBOX = "sandbox", "Sandbox"
        PRODUCAO = "producao", "Produção"

    class Situacao(models.TextChoices):
        NAO_CONFIGURADA = "nao_configurada", "Não configurada"
        NAO_TESTADA = "nao_testada", "Configurada, não testada"
        CONECTADA = "conectada", "Conectada"
        COM_ERRO = "com_erro", "Com erro"

    banco = models.CharField(max_length=10, choices=Banco.choices, default=Banco.C6)
    agencia = models.CharField(max_length=10, blank=True)
    conta = models.CharField(max_length=20, blank=True)
    convenio = models.CharField(max_length=30, blank=True)
    carteira = models.CharField(max_length=10, blank=True)
    chave_pix = models.CharField(max_length=77, blank=True)
    ambiente = models.CharField(max_length=10, choices=Ambiente.choices, default=Ambiente.SANDBOX)
    token_cobranca_api = TextoCifrado(blank=True, help_text="Token opaco bapi_…")
    certificado_cn = models.CharField(max_length=160, blank=True)
    certificado_cnpj = models.CharField(max_length=14, blank=True)
    certificado_valido_ate = models.DateField(null=True, blank=True)
    situacao = models.CharField(max_length=16, choices=Situacao.choices, default=Situacao.NAO_CONFIGURADA)
    testado_em = models.DateTimeField(null=True, blank=True)
    ultimo_erro = models.TextField(blank=True)
    # Meios aceitos, separados para kits e ingressos (usuário, 04/12/2026).
    kits_pix = models.BooleanField(default=True)
    kits_cartao = models.BooleanField(default=False)
    kits_boleto = models.BooleanField(default=False)
    ingressos_pix = models.BooleanField(default=True)
    ingressos_cartao = models.BooleanField(default=False)
    ingressos_boleto = models.BooleanField(default=False)
    # Cartão: link de pagamento do C6, juros_por=loja, parcelas fixas.
    cartao_parcelas_max = models.PositiveSmallIntegerField(default=12)
    cartao_sem_juros_ate = models.PositiveSmallIntegerField(default=6)
    cartao_taxa_base = Percentual(default=2.79)
    cartao_adicional_por_parcela = Percentual(default=1.29)
    cartao_tarifa_por_venda = Dinheiro(default=0.35)
    cartao_repassar_tarifa = models.BooleanField(default=True)
    # Pix Automático do BACEN na venda de kits (HU-184): Jornada 3, mensal, só no C6.
    kits_pix_automatico = models.BooleanField(default=False)
    pix_automatico_parcelas_max = models.PositiveSmallIntegerField(default=6)
    # Boleto (Release 2, HU-057).
    boleto_vencimento_dias_uteis = models.PositiveSmallIntegerField(default=1)
    boleto_aceitar_ate_dias_antes = models.PositiveSmallIntegerField(default=7)

    class Meta:
        verbose_name = "conta de recebimento"
        constraints = [
            models.CheckConstraint(condition=Q(id=1), name="conta_recebimento_linha_unica"),
            models.CheckConstraint(
                condition=Q(cartao_parcelas_max__gte=1, cartao_parcelas_max__lte=12), name="parcelas_1_a_12"
            ),
            models.CheckConstraint(
                condition=Q(cartao_sem_juros_ate__lte=F("cartao_parcelas_max")), name="sem_juros_ate_maximo"
            ),
            models.CheckConstraint(
                condition=Q(kits_pix=True) | Q(kits_cartao=True) | Q(kits_boleto=True), name="kits_um_meio_ativo"
            ),
            models.CheckConstraint(
                condition=Q(ingressos_pix=True) | Q(ingressos_cartao=True) | Q(ingressos_boleto=True),
                name="ingressos_um_meio_ativo",
            ),
            # Cartão só no C6 (HU-007).
            models.CheckConstraint(
                condition=Q(banco="c6") | (Q(kits_cartao=False) & Q(ingressos_cartao=False)),
                name="cartao_so_no_c6",
            ),
            models.CheckConstraint(
                condition=Q(pix_automatico_parcelas_max__gte=2, pix_automatico_parcelas_max__lte=6),
                name="pix_automatico_2_a_6",
            ),
            # O C6 é o único banco com o Pix Automático validado na Cobranca-API (HU-184).
            models.CheckConstraint(condition=Q(banco="c6") | Q(kits_pix_automatico=False), name="pix_automatico_so_no_c6"),
        ]


class CarteiraDigital(LinhaUnica):
    """Credenciais da Carteira do Google e da Apple Wallet (HU-064). Configuração, não código.

    Sem as credenciais de um lado, o botão dele não aparece. As chaves privadas ficam cifradas
    (``TextoCifrado``), como o token da Cobranca-API; certificados públicos ficam em claro.
    """

    google_emissor_id = models.CharField(max_length=30, blank=True, help_text="Issuer ID do Google Pay & Wallet Console")
    google_conta_servico = models.EmailField(blank=True, help_text="client_email da conta de serviço")
    google_chave_privada = TextoCifrado(blank=True, help_text="private_key da conta de serviço (PEM)")
    apple_pass_type_id = models.CharField(max_length=120, blank=True, help_text="pass.com.exemplo.ingressos")
    apple_team_id = models.CharField(max_length=20, blank=True)
    apple_certificado = models.TextField(blank=True, help_text="Certificado do Pass Type ID (PEM)")
    apple_chave_privada = TextoCifrado(blank=True, help_text="Chave privada do certificado (PEM, sem senha)")
    apple_wwdr = models.TextField(blank=True, help_text="Certificado intermediário WWDR da Apple (PEM)")

    class Meta:
        verbose_name_plural = "carteira digital"
        constraints = [models.CheckConstraint(condition=Q(id=1), name="carteira_linha_unica")]

    @property
    def google_pronta(self):
        return bool(self.google_emissor_id and self.google_conta_servico and self.google_chave_privada)

    @property
    def apple_pronta(self):
        """Completa e com o certificado do Pass Type ID dentro da validade (vencido, o botão some)."""
        completa = bool(self.apple_pass_type_id and self.apple_team_id and self.apple_certificado and self.apple_chave_privada
                        and self.apple_wwdr)
        return completa and not self.apple_vencida

    @property
    def apple_vencida(self):
        from django.utils import timezone

        from .carteira import _certificado

        cert = _certificado(self.apple_certificado) if self.apple_certificado else None
        return bool(cert and cert.not_valid_after_utc < timezone.now())
