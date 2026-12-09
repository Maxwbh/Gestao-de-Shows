"""Bases e utilitários comuns a todos os módulos.

Convenções (ver ../../README.md):
- Valores em Decimal(12, 2), em reais. Datas com fuso (USE_TZ=True).
- Cadastros não são excluídos quando em uso: ficam inativos (HU-177).
- Nome único sem diferenciar maiúsculas e acentos: campo ``nome_normalizado``
  preenchido no save() (minúsculas, sem acento) com UniqueConstraint.
"""
import unicodedata

from django.db import models


def normalizar(texto: str) -> str:
    """Minúsculas, sem acentos e sem espaços repetidos (HU-177)."""
    sem_acento = unicodedata.normalize("NFKD", texto or "")
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return " ".join(sem_acento.lower().split())


class ModeloBase(models.Model):
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class CadastroBase(ModeloBase):
    """Cadastro com situação Ativo/Inativo e nome único normalizado (HU-177)."""

    nome = models.CharField(max_length=120)
    nome_normalizado = models.CharField(max_length=120, editable=False)
    ativo = models.BooleanField(default=True)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        self.nome_normalizado = normalizar(self.nome)
        super().save(*args, **kwargs)


class EnderecoMixin(models.Model):
    cep = models.CharField(max_length=9)
    logradouro = models.CharField(max_length=160)
    numero = models.CharField(max_length=20, blank=True)
    complemento = models.CharField(max_length=80, blank=True)
    bairro = models.CharField(max_length=80, blank=True)
    cidade = models.CharField(max_length=80)
    uf = models.CharField(max_length=2)

    class Meta:
        abstract = True


class Dinheiro(models.DecimalField):
    """Valor em reais com 2 casas (arquitetura, regras técnicas)."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_digits", 12)
        kwargs.setdefault("decimal_places", 2)
        super().__init__(*args, **kwargs)


class Percentual(models.DecimalField):
    """Percentual de 0,00 a 100,00."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_digits", 5)
        kwargs.setdefault("decimal_places", 2)
        super().__init__(*args, **kwargs)


class TextoCifrado(models.TextField):
    """Marcador de segredo cifrado em repouso (só o token da Cobranca-API).

    CPF, CNPJ e celular ficam planos (usuário, 09/12/2026). Na implementação,
    trocar por um campo cifrado (ex.: django-cryptography ou pgcrypto).
    """


class TipoDesconto(models.TextChoices):
    PERCENTUAL = "percentual", "Percentual"
    VALOR_POR_INGRESSO = "valor_ingresso", "Valor fixo por ingresso"
    VALOR_POR_PEDIDO = "valor_pedido", "Valor fixo por pedido"
    GRATUITO = "gratuito", "Ingresso gratuito"
    A_DEFINIR = "a_definir", "A definir"


class MeioPagamento(models.TextChoices):
    PIX = "pix", "Pix"
    CARTAO = "cartao", "Cartão de crédito"
    BOLETO = "boleto", "Boleto (Release 2)"
