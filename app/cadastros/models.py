"""Cadastros da administração — EP03 e EP15 (HU-020, 171, 172, 177, 179)."""
import re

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

    class Categoria(models.TextChoices):
        """Define o ícone e o texto do selo (padrão de ícones, 30/12/2026); não muda preço nem direito."""
        INTEIRA = "inteira", "Inteira"
        ESTUDANTE = "estudante", "Estudante"
        ID_JOVEM = "id_jovem", "ID Jovem"
        IDOSO = "idoso", "60+"
        PCD = "pcd", "PCD"
        ACOMPANHANTE = "acompanhante", "Acompanhante"
        PROFESSOR = "professor", "Professor"
        CRIANCA = "crianca", "Criança"
        MEIA = "meia", "Meia"
        CORTESIA = "cortesia", "Cortesia"

    # Inteira sem ícone e 60+ como selo tipográfico (sem ícone): o texto já identifica.
    ICONES = {"estudante": "graduation-cap", "id_jovem": "id-card", "pcd": "accessibility", "acompanhante": "users-round",
              "professor": "book-open", "crianca": "baby", "meia": "ticket-percent", "cortesia": "gift"}

    regra_preco = models.CharField(max_length=12, choices=RegraPreco.choices)
    categoria = models.CharField(max_length=12, choices=Categoria.choices, default=Categoria.MEIA,
                                 help_text="Ícone e selo na compra, na carteira e na portaria")
    percentual_inteira = Percentual(null=True, blank=True, help_text="100 = Inteira, 50 = Meia")
    valor_fixo = Dinheiro(null=True, blank=True)
    eh_meia_entrada = models.BooleanField(default=False)
    grupo_com_direito = models.CharField(max_length=200, blank=True)
    documentos_aceitos = models.TextField(blank=True, help_text="Exibido na página do evento e no check-in")
    conta_na_cota_meia = models.BooleanField(default=False, help_text="Cota de 40% (Lei 12.933/2013): só alerta")
    conta_no_maximo_meias = models.BooleanField(default=True, help_text="Idoso (60+) vem desmarcado (HU-032)")
    exige_conferencia_portaria = models.BooleanField(default=False, help_text="Alerta de meia (HU-074)")
    rotulo_curto = models.CharField(
        max_length=12, blank=True, help_text="Selo das outras meias (categoria Meia). Vazio: Meia"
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
        """Texto curto do selo (compra, carteira, portaria): o da categoria; nas outras meias, o rótulo curto."""
        if self.categoria == self.Categoria.MEIA:
            return self.rotulo_curto or "Meia"
        return self.get_categoria_display()

    @property
    def nome_complemento(self):
        """Nome ao lado do selo sem repetir o selo (pedido do usuário, 30/12/2026): com o selo 60+,
        "Meia-entrada idoso (60+)" vira "Meia-entrada idoso"; com Estudante, "Meia-entrada estudante" vira "Meia-entrada"."""
        selo = self.selo
        padrao = re.escape(selo)
        nome = re.sub(r"\(\s*" + padrao + r"\s*\)", " ", self.nome, flags=re.IGNORECASE)
        nome = re.sub(r"(?<!\w)" + padrao + r"(?!\w)", " ", nome, flags=re.IGNORECASE)
        nome = re.sub(r"\s+", " ", nome).strip(" -–·,")
        if not nome or nome.casefold() == selo.casefold():
            return ""
        return nome[0].upper() + nome[1:]

    @property
    def icone(self):
        """Ícone do selo pela categoria (configuracoes/icones.py); vazio na Inteira e no 60+."""
        return self.ICONES.get(self.categoria, "")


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
