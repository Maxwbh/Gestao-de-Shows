"""Contas e permissões — EP01 (HU-001, 002, 004, 005).

Um único modelo de usuário para comprador e equipe. Quem é da equipe tem um
``MembroEquipe``. Login social (Google) via django-allauth, que cria as
próprias tabelas (socialaccount_*), fora deste modelo.
"""
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.db.models import Q

from comum.models import ModeloBase, TextoCifrado


class Usuario(AbstractBaseUser, PermissionsMixin, ModeloBase):
    """Conta de comprador e/ou de equipe (HU-001, HU-002)."""

    nome = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    email_confirmado_em = models.DateTimeField(null=True, blank=True)
    # CPF: cifrado em repouso; hash (HMAC do CPF só com dígitos) para unicidade
    # e busca exata na portaria e no atendimento; máscara pronta para exibir.
    cpf_cifrado = TextoCifrado(blank=True)
    cpf_hash = models.CharField(max_length=64, null=True, blank=True, unique=True)
    cpf_mascarado = models.CharField(max_length=14, blank=True, help_text="***.456.789-**")
    celular_cifrado = TextoCifrado(blank=True)
    # Bloqueio após 5 tentativas inválidas (HU-002).
    tentativas_login_invalidas = models.PositiveSmallIntegerField(default=0)
    bloqueado_ate = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    # LGPD: conta anonimizada mantém pedidos e pagamentos sem identificar a pessoa (HU-066).
    anonimizado_em = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nome"]

    class Meta:
        verbose_name = "usuário"

    def __str__(self):
        return self.email


class Perfil(models.TextChoices):
    """Perfis fixos do MVP (HU-005)."""

    ADMINISTRADOR = "administrador", "Administrador"
    PRODUTOR = "produtor", "Produtor"
    FINANCEIRO = "financeiro", "Financeiro"
    PORTARIA = "portaria", "Portaria"


class MembroEquipe(ModeloBase):
    """Pessoa da equipe da produtora (HU-004, HU-005)."""

    class Situacao(models.TextChoices):
        ATIVO = "ativo", "Ativo"
        SUSPENSO = "suspenso", "Suspenso"

    usuario = models.OneToOneField(Usuario, on_delete=models.PROTECT, related_name="membro_equipe")
    perfil = models.CharField(max_length=20, choices=Perfil.choices)
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.ATIVO)
    # Vazio = todos os eventos. Portaria vê só os atribuídos (HU-005, HU-176).
    eventos_permitidos = models.ManyToManyField("eventos.Evento", blank=True, related_name="+")
    ultimo_acesso_em = models.DateTimeField(null=True, blank=True)
    suspenso_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "membro da equipe"
        verbose_name_plural = "equipe"


class ConviteEquipe(ModeloBase):
    """Convite por e-mail, expira em 7 dias (HU-004)."""

    class Situacao(models.TextChoices):
        PENDENTE = "pendente", "Convidado"
        ACEITO = "aceito", "Aceito"
        CANCELADO = "cancelado", "Cancelado"
        EXPIRADO = "expirado", "Expirado"

    nome = models.CharField(max_length=150)
    email = models.EmailField()
    perfil = models.CharField(max_length=20, choices=Perfil.choices)
    eventos_permitidos = models.ManyToManyField("eventos.Evento", blank=True, related_name="+")
    token_hash = models.CharField(max_length=64, unique=True)
    expira_em = models.DateTimeField()
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.PENDENTE)
    convidado_por = models.ForeignKey(Usuario, on_delete=models.PROTECT, related_name="convites_enviados")
    reenviado_em = models.DateTimeField(null=True, blank=True)
    aceito_por = models.ForeignKey(Usuario, on_delete=models.PROTECT, null=True, blank=True, related_name="+")

    class Meta:
        constraints = [
            # Um convite pendente por e-mail.
            models.UniqueConstraint(
                fields=["email"], condition=Q(situacao="pendente"), name="convite_pendente_unico_por_email"
            ),
        ]
