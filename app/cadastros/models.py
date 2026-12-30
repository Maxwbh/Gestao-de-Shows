"""Cadastros da administração — EP03 e EP15 (HU-020, 171, 172, 177, 179)."""
from django.db import models
from django.db.models import Q

from comum.models import CadastroBase, Dinheiro, EnderecoMixin, ModeloBase, Percentual


class Local(CadastroBase, EnderecoMixin):
    """Local do evento, sem mapa nem setores no MVP (HU-020)."""

    fuso_horario = models.CharField(max_length=40, default="America/Sao_Paulo")
    capacidade_maxima = models.PositiveIntegerField(help_text="Capacidade do alvará")
    tem_rampa = models.BooleanField(default=False)
    tem_banheiro_adaptado = models.BooleanField(default=False)
    estacionamento = models.CharField(max_length=200, blank=True)
    observacoes = models.TextField(blank=True, help_text="Observações para o comprador")
    foto = models.ImageField(upload_to="locais/", blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    class Meta:
        verbose_name_plural = "locais"
        constraints = [
            models.UniqueConstraint(fields=["nome_normalizado"], name="local_nome_unico"),
            models.CheckConstraint(condition=Q(capacidade_maxima__gt=0), name="local_capacidade_positiva"),
        ]


class TipoEntrada(CadastroBase):
    """Inteira, meias e outros tipos, com regra de preço e documentos (HU-171, HU-032)."""

    class RegraPreco(models.TextChoices):
        PERCENTUAL_INTEIRA = "percentual", "% da inteira"
        VALOR_FIXO = "valor_fixo", "Valor fixo"
        GRATUITO = "gratuito", "Gratuito"

    regra_preco = models.CharField(max_length=12, choices=RegraPreco.choices)
    percentual_inteira = Percentual(null=True, blank=True, help_text="100 = Inteira, 50 = Meia")
    valor_fixo = Dinheiro(null=True, blank=True)
    eh_meia_entrada = models.BooleanField(default=False)
    grupo_com_direito = models.CharField(max_length=200, blank=True)
    documentos_aceitos = models.TextField(blank=True, help_text="Exibido na página do evento e no check-in")
    conta_na_cota_meia = models.BooleanField(default=False, help_text="Cota de 40% (Lei 12.933/2013): só alerta")
    conta_no_maximo_meias = models.BooleanField(default=True, help_text="Idoso (60+) vem desmarcado (HU-032)")
    exige_conferencia_portaria = models.BooleanField(default=False, help_text="Alerta de meia (HU-074)")
    rotulo_curto = models.CharField(
        max_length=12, blank=True, help_text="Selo curto na compra (ex.: Meia, 60+, PCD). Vazio: usa o nome"
    )

    class Meta:
        verbose_name = "tipo de entrada"
        verbose_name_plural = "tipos de entrada"
        constraints = [
            models.UniqueConstraint(fields=["nome_normalizado"], name="tipo_entrada_nome_unico"),
            models.CheckConstraint(
                condition=~Q(regra_preco="percentual") | Q(percentual_inteira__gt=0, percentual_inteira__lte=100),
                name="tipo_entrada_percentual_valido",
            ),
            models.CheckConstraint(
                condition=~Q(regra_preco="valor_fixo") | Q(valor_fixo__gte=0), name="tipo_entrada_valor_fixo_valido"
            ),
        ]


    @property
    def selo(self):
        """Texto do selo discreto do ingresso na compra (participantes)."""
        return self.rotulo_curto or self.nome

    @property
    def icone(self):
        """Ícone do selo, pelo nome (padrão de ícones, configuracoes/icones.py); sem desconto, o ingresso."""
        from unicodedata import combining, normalize

        from configuracoes.icones import TIPOS_DE_ENTRADA

        texto = "".join(c for c in normalize("NFD", f"{self.nome} {self.rotulo_curto}".lower()) if not combining(c))
        for termos, icone in TIPOS_DE_ENTRADA:
            if any(t in texto for t in termos):
                return icone
        sem_desconto = self.regra_preco == self.RegraPreco.PERCENTUAL_INTEIRA and self.percentual_inteira == 100
        return "ticket" if sem_desconto and not self.eh_meia_entrada else "ticket-percent"


class CategoriaEvento(CadastroBase):
    """Categoria exigida para publicar (HU-012). No MVP a instalação cria só a
    categoria "Base", já escolhida no assistente (usuário, 09/12/2026); a tela
    de manutenção é da Release 2 (HU-179)."""

    BASE = "Base"

    ordem = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = "categoria de evento"
        verbose_name_plural = "categorias de evento"
        constraints = [models.UniqueConstraint(fields=["nome_normalizado"], name="categoria_nome_unico")]


class TextoLegal(models.TextChoices):
    TERMOS_DE_USO = "termos", "Termos de Uso"
    PRIVACIDADE = "privacidade", "Política de Privacidade"
    POLITICA_EVENTO = "politica_evento", "Política do evento (cancelamento, transferência, meia, crianças)"


class VersaoTextoLegal(ModeloBase):
    """Versões dos textos legais (HU-172) e da política do evento (HU-019).

    ``evento`` vazio = texto padrão da produtora; preenchido = texto próprio do
    evento. Versão publicada é somente leitura; publicar uma nova substitui a
    vigente sem apagá-la. O pedido guarda a versão aceita de cada evento (AceitePolitica).
    """

    class Situacao(models.TextChoices):
        RASCUNHO = "rascunho", "Rascunho"
        PUBLICADA = "publicada", "Publicada (vigente)"
        SUBSTITUIDA = "substituida", "Substituída"

    tipo = models.CharField(max_length=16, choices=TextoLegal.choices)
    evento = models.ForeignKey("eventos.Evento", on_delete=models.PROTECT, null=True, blank=True, related_name="politicas")
    versao = models.PositiveIntegerField()
    titulo = models.CharField(max_length=160)
    texto = models.TextField()
    situacao = models.CharField(max_length=12, choices=Situacao.choices, default=Situacao.RASCUNHO)
    publicada_em = models.DateTimeField(null=True, blank=True)
    publicada_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")

    class Meta:
        verbose_name = "versão de texto legal"
        constraints = [
            models.UniqueConstraint(fields=["tipo", "evento", "versao"], name="versao_texto_unica", nulls_distinct=False),
            models.UniqueConstraint(
                fields=["tipo", "evento"],
                condition=Q(situacao="publicada"),
                name="uma_versao_vigente_por_texto",
                nulls_distinct=False,
            ),
        ]
