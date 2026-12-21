"""Incentivo à cultura — EP16 (HU-190 a 196).

As regras de cada lei são configuração (HU-190): o sistema traz a Lei Rouanet
(IN MinC nº 29/2026) preenchida e o administrador ajusta ou cria outras. O
evento incentivado guarda uma cópia da regra na hora em que foi marcado
(``EventoIncentivado.regra_copia``): mudar a regra depois não muda o evento.
"""
from django.db import models
from django.db.models import Q

from comum.models import CadastroBase, Dinheiro, ModeloBase, Percentual


class RegraIncentivo(CadastroBase):
    orgao = models.CharField(max_length=160, blank=True, help_text="Ex.: Ministério da Cultura")
    norma = models.CharField(max_length=200, blank=True, help_text="Norma de referência, ex.: IN MinC nº 29/2026")
    preco_medio_inteiro_max = Dinheiro(null=True, blank=True, help_text="Teto do preço médio do inteiro")
    valor_por_pessoa_max = Dinheiro(null=True, blank=True, help_text="Valor por pessoa beneficiada")
    meia_estudante_min = Percentual(null=True, blank=True, help_text="% mínimo de meia de estudante sobre os vendidos")
    tipo_meia_estudante = models.ForeignKey("cadastros.TipoEntrada", on_delete=models.PROTECT, null=True, blank=True,
                                            related_name="+")
    acoes_formativas_pct = Percentual(null=True, blank=True, help_text="% do público previsto")
    acoes_formativas_min = models.PositiveIntegerField(null=True, blank=True)
    acoes_formativas_max = models.PositiveIntegerField(null=True, blank=True)
    prazo_prestacao_dias = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Contado do fim da última sessão")
    guarda_anos = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Guarda dos dados e documentos")
    texto_credito = models.TextField(blank=True)
    exige_classificacao = models.BooleanField(default=True, help_text="Classificação indicativa em destaque")

    class Meta:
        verbose_name = "regra de incentivo"
        verbose_name_plural = "regras de incentivo"
        ordering = ["nome"]
        constraints = [models.UniqueConstraint(fields=["nome_normalizado"], name="regra_incentivo_nome_unico")]

    def __str__(self):
        return self.nome


class CotaIncentivo(ModeloBase):
    """Cota do plano de distribuição. A base de cálculo é o total de ingressos do plano."""

    class Tipo(models.TextChoices):
        GRATUITA = "gratuita", "Gratuita"
        PRECO_MAXIMO = "preco_maximo", "Com preço máximo"

    class Limite(models.TextChoices):
        MINIMO = "minimo", "Mínimo"
        MAXIMO = "maximo", "Máximo"

    regra = models.ForeignKey(RegraIncentivo, on_delete=models.CASCADE, related_name="cotas")
    chave = models.SlugField(max_length=40, help_text="Identifica a cota no evento: patrocinador, proponente, social…")
    nome = models.CharField(max_length=120)
    tipo = models.CharField(max_length=14, choices=Tipo.choices)
    limite = models.CharField(max_length=8, choices=Limite.choices)
    percentual = Percentual()
    preco_maximo = Dinheiro(null=True, blank=True)
    sobra_para = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="+",
                                   help_text="A sobra desta cota pode ir para outra")
    ordem = models.PositiveSmallIntegerField(default=0)
    ativa = models.BooleanField(default=True)

    class Meta:
        verbose_name = "cota de incentivo"
        ordering = ["regra", "ordem"]
        constraints = [
            models.UniqueConstraint(fields=["regra", "chave"], name="cota_chave_unica_na_regra"),
            models.CheckConstraint(condition=Q(percentual__gt=0) & Q(percentual__lte=100), name="cota_percentual_valido"),
            models.CheckConstraint(condition=~Q(tipo="preco_maximo") | Q(preco_maximo__isnull=False),
                                   name="cota_preco_maximo_informado"),
        ]


class MarcaIncentivo(ModeloBase):
    """Marca obrigatória da regra e onde aparece (HU-190)."""

    regra = models.ForeignKey(RegraIncentivo, on_delete=models.CASCADE, related_name="marcas")
    nome = models.CharField(max_length=120)
    imagem = models.ImageField(upload_to="incentivo/", blank=True)
    na_pagina = models.BooleanField(default=True)
    no_ingresso = models.BooleanField(default=True)
    nos_emails = models.BooleanField(default=True)
    ordem = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["regra", "ordem", "pk"]


class EventoIncentivado(ModeloBase):
    """Evento com incentivo à cultura (HU-191). ``regra_copia``: valores da regra na hora da marcação."""

    evento = models.OneToOneField("eventos.Evento", on_delete=models.CASCADE, related_name="incentivo")
    regra = models.ForeignKey(RegraIncentivo, on_delete=models.PROTECT, related_name="eventos")
    regra_copia = models.JSONField()
    numero_projeto = models.CharField(max_length=40, blank=True, help_text="Ex.: Pronac")
    proponente = models.CharField(max_length=160, blank=True)
    marcado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+")

    class Meta:
        verbose_name = "evento incentivado"


class Patrocinador(ModeloBase):
    incentivado = models.ForeignKey(EventoIncentivado, on_delete=models.CASCADE, related_name="patrocinadores")
    nome = models.CharField(max_length=160)
    cnpj = models.CharField(max_length=14, blank=True)
    valor_investido = Dinheiro(null=True, blank=True)

    class Meta:
        ordering = ["pk"]
