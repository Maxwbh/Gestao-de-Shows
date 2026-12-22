"""Contas e permissões — EP01 (HU-001, 002, 004, 005).

Um único modelo de usuário para comprador e equipe. Quem é da equipe tem um
``MembroEquipe``. Login social (Google) via django-allauth, que cria as
próprias tabelas (socialaccount_*), fora deste modelo.
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import Q

from comum.models import ModeloBase


class UsuarioManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **campos):
        if not email:
            raise ValueError("Informe o e-mail")
        usuario = self.model(email=self.normalize_email(email).lower(), **campos)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, email, password=None, **campos):
        campos.update(is_staff=True, is_superuser=True)
        return self.create_user(email, password, **campos)


class Usuario(AbstractBaseUser, PermissionsMixin, ModeloBase):
    """Conta de comprador e/ou de equipe (HU-001, HU-002)."""

    nome = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    email_confirmado_em = models.DateTimeField(null=True, blank=True)
    # CPF e celular guardados planos, só dígitos (usuário, 09/12/2026). A máscara
    # é aplicada na tela, menos na listagem do Financeiro (Lei Rouanet, HU-081).
    cpf = models.CharField(max_length=11, null=True, blank=True, unique=True, help_text="Só dígitos, validado (HU-001)")
    celular = models.CharField(max_length=11, blank=True, help_text="DDD + número, só dígitos")
    # Bloqueio após 5 tentativas inválidas (HU-002).
    tentativas_login_invalidas = models.PositiveSmallIntegerField(default=0)
    bloqueado_ate = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = UsuarioManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nome"]

    class Meta:
        verbose_name = "usuário"
        constraints = [
            models.CheckConstraint(condition=Q(cpf__regex=r"^[0-9]{11}$"), name="cpf_so_digitos"),
        ]

    def __str__(self):
        return self.email


class Perfil(models.TextChoices):
    """Perfis fixos do MVP (HU-005)."""

    ADMINISTRADOR = "administrador", "Administrador"
    PRODUTOR = "produtor", "Produtor"
    FINANCEIRO = "financeiro", "Financeiro"
    PORTARIA = "portaria", "Portaria"
    BILHETERIA = "bilheteria", "Bilheteria"


class MembroEquipe(ModeloBase):
    """Pessoa da equipe da produtora (HU-004, HU-005), com um ou mais perfis cumulativos.

    Administrador, Produtor e Financeiro valem para o sistema todo; Portaria e Bilheteria,
    só nos espetáculos liberados em ``AcessoEspetaculo`` para aquele perfil."""

    class Situacao(models.TextChoices):
        ATIVO = "ativo", "Ativo"
        SUSPENSO = "suspenso", "Suspenso"

    usuario = models.OneToOneField(Usuario, on_delete=models.PROTECT, related_name="membro_equipe")
    perfis = ArrayField(models.CharField(max_length=20, choices=Perfil.choices), default=list)
    # Contato interno: opcional, só o Administrador vê (Usuários). Não vai para e-mails, logs nem telas públicas.
    telefone = models.CharField(max_length=20, blank=True)
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.ATIVO)
    ultimo_acesso_em = models.DateTimeField(null=True, blank=True)
    suspenso_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "membro da equipe"
        verbose_name_plural = "equipe"

    def __str__(self):
        return self.usuario.email

    def tem(self, perfil):
        return perfil in self.perfis


class AcessoEspetaculo(ModeloBase):
    """Permissão de um perfil operacional (Portaria ou Bilheteria) num espetáculo."""

    membro = models.ForeignKey(MembroEquipe, on_delete=models.CASCADE, related_name="acessos")
    evento = models.ForeignKey("eventos.Evento", on_delete=models.CASCADE, related_name="+")
    perfil = models.CharField(max_length=20, choices=[(Perfil.PORTARIA.value, Perfil.PORTARIA.label),
                                                      (Perfil.BILHETERIA.value, Perfil.BILHETERIA.label)])
    concedido_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")

    class Meta:
        verbose_name = "acesso a espetáculo"
        verbose_name_plural = "acessos a espetáculos"
        constraints = [models.UniqueConstraint(fields=["membro", "evento", "perfil"], name="acesso_espetaculo_unico")]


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
