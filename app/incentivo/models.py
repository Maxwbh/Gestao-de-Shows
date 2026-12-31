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
    # Plano de UX, B8: a edição vira rascunho; publicar cria a versão seguinte. Os eventos guardam a versão.
    versao = models.PositiveIntegerField(default=1)
    publicada_em = models.DateTimeField(null=True, blank=True)
    rascunho = models.JSONField(null=True, blank=True, help_text="Formulário em edição, ainda não publicado")
    rascunho_em = models.DateTimeField(null=True, blank=True)
    rascunho_por = models.ForeignKey("contas.Usuario", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")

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
    # Avisos por e-mail antes do fim do prazo da prestação de contas (HU-195), em dias.
    avisos_prazo = models.CharField(max_length=20, default="15,5")

    class Meta:
        verbose_name = "evento incentivado"


class Patrocinador(ModeloBase):
    incentivado = models.ForeignKey(EventoIncentivado, on_delete=models.CASCADE, related_name="patrocinadores")
    nome = models.CharField(max_length=160)
    cnpj = models.CharField(max_length=14, blank=True)
    valor_investido = Dinheiro(null=True, blank=True)

    class Meta:
        ordering = ["pk"]


# --- Lote B: entidades, lotes de cortesia, relatório e ações formativas (HU-193, HU-195, HU-196) ---

class Entidade(CadastroBase):
    """Escola ou entidade que recebe cortesias e ações formativas (HU-193)."""

    class Tipo(models.TextChoices):
        ESCOLA_PUBLICA = "escola_publica", "Escola pública"
        ENTIDADE_SOCIAL = "entidade_social", "Entidade social"
        OUTRA = "outra", "Outra"

    cnpj = models.CharField(max_length=14, blank=True)
    tipo = models.CharField(max_length=20, choices=Tipo.choices, default=Tipo.ESCOLA_PUBLICA)
    responsavel = models.CharField(max_length=150, blank=True)
    email = models.EmailField(blank=True)
    telefone = models.CharField(max_length=20, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["nome_normalizado"], name="entidade_nome_unico")]


class LoteCortesia(ModeloBase):
    """Lote de cortesias de uma entidade numa sessão (HU-193): um pedido sem cobrança com os ingressos."""

    class Situacao(models.TextChoices):
        ATIVO = "ativo", "Ativo"
        CANCELADO = "cancelado", "Cancelado"

    evento = models.ForeignKey("eventos.Evento", on_delete=models.CASCADE, related_name="lotes_cortesia")
    entidade = models.ForeignKey(Entidade, on_delete=models.PROTECT, related_name="lotes")
    sessao = models.ForeignKey("eventos.Sessao", on_delete=models.PROTECT, related_name="+")
    quantidade = models.PositiveIntegerField()
    cota = models.CharField(max_length=40, blank=True)
    pedido = models.OneToOneField("pedidos.Pedido", on_delete=models.PROTECT, related_name="lote_cortesia")
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.ATIVO)
    liberados = models.PositiveIntegerField(default=0, help_text="Ingressos sem uso liberados para redistribuir")
    redistribuido_de = models.ForeignKey("self", on_delete=models.PROTECT, null=True, blank=True, related_name="redistribuicoes")
    criado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+")

    class Meta:
        ordering = ["-criado_em"]
        constraints = [models.CheckConstraint(condition=Q(quantidade__gte=1), name="lote_cortesia_quantidade")]

    @property
    def nome_cota(self):
        """Nome da cota na cópia da regra do evento; a chave, se a cota não estiver mais lá."""
        if not self.cota:
            return ""
        inc = getattr(self.evento, "incentivo", None)
        cotas = inc.regra_copia.get("cotas", []) if inc else []
        return next((c["nome"] for c in cotas if c["chave"] == self.cota), self.cota)


class MedidaAcesso(ModeloBase):
    """Medida de acessibilidade ou de ampliação de acesso registrada pelo produtor (HU-195)."""

    class Tipo(models.TextChoices):
        ACESSIBILIDADE = "acessibilidade", "Acessibilidade"
        AMPLIACAO = "ampliacao", "Ampliação de acesso"

    evento = models.ForeignKey("eventos.Evento", on_delete=models.CASCADE, related_name="medidas_acesso")
    tipo = models.CharField(max_length=15, choices=Tipo.choices)
    descricao = models.CharField(max_length=300)
    sessao = models.ForeignKey("eventos.Sessao", on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    # Privada: só pela view do painel (pode ter pessoas na foto).
    foto = models.ImageField(upload_to="prestacao/", blank=True)

    class Meta:
        ordering = ["tipo", "pk"]


class AcaoFormativa(ModeloBase):
    """Oficina, ensaio aberto ou palestra gratuita (HU-196), com inscrição por link ou CSV."""

    evento = models.ForeignKey("eventos.Evento", on_delete=models.CASCADE, related_name="acoes_formativas")
    titulo = models.CharField(max_length=160)
    inicio = models.DateTimeField()
    local = models.CharField(max_length=200)
    publico_alvo = models.CharField(max_length=200, blank=True)
    vagas = models.PositiveIntegerField()
    entidade = models.ForeignKey(Entidade, on_delete=models.PROTECT, null=True, blank=True, related_name="acoes")
    inscricao_aberta = models.BooleanField(default=True)
    foto = models.ImageField(upload_to="prestacao/", blank=True)

    class Meta:
        ordering = ["inicio", "pk"]


class InscricaoAcao(ModeloBase):
    class Origem(models.TextChoices):
        LINK = "link", "Link"
        CSV = "csv", "Lista importada"
        PAINEL = "painel", "Painel"

    acao = models.ForeignKey(AcaoFormativa, on_delete=models.CASCADE, related_name="inscricoes")
    nome = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    escola = models.CharField(max_length=160, blank=True)
    origem = models.CharField(max_length=6, choices=Origem.choices, default=Origem.LINK)
    presente_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["nome", "pk"]
        constraints = [models.UniqueConstraint(fields=["acao", "email"], condition=~Q(email=""), name="inscricao_email_unico")]
