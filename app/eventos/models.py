"""Eventos, sessões e janelas de venda — EP02 (HU-010 a 019, 140 a 148, 181)."""
from django.db import models
from django.db.models import F, Q

from comum.models import ModeloBase


class Evento(ModeloBase):
    class Status(models.TextChoices):
        """Status simples no MVP (HU-011)."""

        RASCUNHO = "rascunho", "Rascunho"
        PUBLICADO = "publicado", "Publicado"
        VENDAS_ENCERRADAS = "vendas_encerradas", "Vendas encerradas"
        REALIZADO = "realizado", "Realizado"
        CANCELADO = "cancelado", "Cancelado"

    class Visibilidade(models.TextChoices):
        PUBLICO = "publico", "Público (vitrine)"
        PRIVADO = "privado", "Privado (só por link, HU-148)"

    class Classificacao(models.TextChoices):
        LIVRE = "L", "Livre"
        A10 = "10", "10 anos"
        A12 = "12", "12 anos"
        A14 = "14", "14 anos"
        A16 = "16", "16 anos"
        A18 = "18", "18 anos"

    nome = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True)
    descricao = models.TextField(blank=True, help_text="Texto rico (HTML sanitizado)")
    categoria = models.ForeignKey("cadastros.CategoriaEvento", on_delete=models.PROTECT, null=True, blank=True)
    classificacao = models.CharField(max_length=2, choices=Classificacao.choices, default=Classificacao.LIVRE)
    fuso_horario = models.CharField(max_length=40, default="America/Sao_Paulo")
    # Local e capacidade do evento em cada local ficam em EventoLocal; a sessão aponta
    # para EventoLocal (usuário, 09/12/2026): o mesmo evento pode ter sessões em locais diferentes.
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RASCUNHO)
    visibilidade = models.CharField(max_length=10, choices=Visibilidade.choices, default=Visibilidade.PUBLICO)
    # Publicação agendada e efetiva (HU-012, HU-147).
    publicar_em = models.DateTimeField(null=True, blank=True)
    publicado_em = models.DateTimeField(null=True, blank=True)
    # Evento só idealizado na venda dos kits (usuário, 10/12/2026): pode ser publicado sem sessão.
    # Preenchido quando a 1ª sessão é cadastrada com o evento publicado; dispara uma vez o e-mail
    # "Data e local definidos" aos titulares de kit (HU-015). Vazio = data e local a definir.
    data_local_definidos_em = models.DateTimeField(null=True, blank=True)
    # Rascunho do assistente (HU-141): etapa em que parou.
    etapa_assistente = models.PositiveSmallIntegerField(default=1)
    # Política: versão vigente padrão ou texto próprio do evento (VersaoTextoLegal.evento) (HU-019).
    usa_politica_padrao = models.BooleanField(default=True)
    # Sobrescrita da regra da produtora; vazio = herda (HU-112).
    limite_ingressos_por_pedido = models.PositiveSmallIntegerField(null=True, blank=True)
    # Cancelamento (HU-018).
    cancelado_em = models.DateTimeField(null=True, blank=True)
    cancelado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    motivo_cancelamento = models.TextField(blank=True)
    criado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="eventos_criados")

    class Meta:
        indexes = [models.Index(fields=["status", "visibilidade"])]


class EventoLocal(ModeloBase):
    """Capacidade do evento num local (usuário, 09/12/2026; HU-015, HU-020).

    O local tem a capacidade máxima (``Local.capacidade_maxima``, ex.: 600). O
    evento, naquele local, tem a sua capacidade (ex.: 520), que vale igual para
    todas as sessões do evento no local, mesmo em datas diferentes; cada sessão
    tem estoque próprio. Padrão na tela = capacidade máxima do local.

    ``capacidade <= Local.capacidade_maxima`` é regra da aplicação (entre
    tabelas): o assistente e o checklist de publicação (HU-143) recusam valor
    acima. Cada sessão aponta para um EventoLocal (FK obrigatória), então toda
    sessão tem capacidade definida pelo banco.
    """

    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name="locais")
    local = models.ForeignKey("cadastros.Local", on_delete=models.PROTECT, related_name="eventos")
    capacidade = models.PositiveIntegerField()

    class Meta:
        verbose_name = "capacidade do evento no local"
        verbose_name_plural = "capacidades do evento nos locais"
        constraints = [
            models.UniqueConstraint(fields=["evento", "local"], name="evento_local_unico"),
            models.CheckConstraint(condition=Q(capacidade__gt=0), name="evento_local_capacidade_positiva"),
        ]


class SessaoQuerySet(models.QuerySet):
    def reservar_lugares(self, sessao_id, n):
        """Baixa atômica de ``n`` lugares na sessão (HU-050, arquitetura).

        A capacidade é a do evento no local da sessão (``EventoLocal.capacidade``),
        não a capacidade máxima do local. Um único UPDATE condicional:

            UPDATE eventos_sessao SET ocupados = ocupados + n
            WHERE id = :sessao AND ativa
              AND ocupados + n <= (SELECT capacidade FROM eventos_eventolocal
                                   WHERE id = eventos_sessao.evento_local_id)

        Devolve True se reservou; False se não há lugares (0 linhas). Rodar dentro
        de transaction.atomic, junto com a criação do pedido.
        """
        capacidade = EventoLocal.objects.filter(pk=models.OuterRef("evento_local_id")).values("capacidade")
        return self.filter(
            pk=sessao_id, ativa=True, ocupados__lte=models.Subquery(capacidade) - n
        ).update(ocupados=F("ocupados") + n) == 1

    def liberar_lugares(self, sessao_id, n):
        """Devolve lugares de reserva expirada, pedido cancelado ou reembolsado."""
        return self.filter(pk=sessao_id, ocupados__gte=n).update(ocupados=F("ocupados") - n) == 1


class HistoricoStatusEvento(models.Model):
    """Mudanças de status com usuário e hora (HU-011)."""

    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name="historico_status")
    de = models.CharField(max_length=20, choices=Evento.Status.choices)
    para = models.CharField(max_length=20, choices=Evento.Status.choices)
    usuario = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, help_text="Vazio = automático")
    em = models.DateTimeField(auto_now_add=True)


class ImagemEvento(ModeloBase):
    """Carrossel; a de ordem 0 é a capa (HU-145). Até 10 por evento (regra na aplicação)."""

    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name="imagens")
    arquivo = models.ImageField(upload_to="eventos/")
    ordem = models.PositiveSmallIntegerField()
    texto_alternativo = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["evento", "ordem"]
        constraints = [
            models.UniqueConstraint(
                fields=["evento", "ordem"], name="imagem_ordem_unica", deferrable=models.Deferrable.DEFERRED
            )
        ]


class Sessao(ModeloBase):
    """Data e horário de um evento num local; o resto é do evento (HU-015).

    A sessão aponta para ``EventoLocal`` (evento + local), não para Evento e
    Local separados (usuário, 09/12/2026): o banco garante que toda sessão tem
    a capacidade do evento naquele local. Evento e local vêm por
    ``evento_local``. O mesmo evento pode ter sessões em locais diferentes.

    ``ocupados`` é o contador do estoque da sessão: reservas vigentes + vendidos.
    A capacidade da sessão é ``EventoLocal.capacidade`` (ex.: 520), limitada pela
    capacidade máxima do local (ex.: 600). Mudar a capacidade do evento no local
    vale para todas as sessões do evento ali. Trocar o local da sessão é trocar
    de ``EventoLocal``. Não há duas sessões com a mesma data e horário no mesmo
    evento e local (único no banco); entre locais diferentes do mesmo evento, a
    regra é da aplicação (HU-015). A baixa é
    condicional e atômica: ``Sessao.objects.reservar_lugares(id, n)``. Não há
    CheckConstraint contra a capacidade porque reduzir a capacidade abaixo do
    vendido é permitido, com aviso (HU-015).
    """

    objects = SessaoQuerySet.as_manager()

    evento_local = models.ForeignKey(EventoLocal, on_delete=models.CASCADE, related_name="sessoes")
    inicio = models.DateTimeField()
    termino = models.DateTimeField(null=True, blank=True)
    abertura_portoes = models.DateTimeField(null=True, blank=True)
    ocupados = models.PositiveIntegerField(default=0)
    ativa = models.BooleanField(default=True)
    # Sessão exclusiva de uma cota do incentivo (HU-192): conta inteira para ela.
    cota_exclusiva = models.CharField(max_length=40, blank=True)

    class Meta:
        verbose_name = "sessão"
        verbose_name_plural = "sessões"
        ordering = ["evento_local", "inicio"]
        constraints = [
            models.UniqueConstraint(fields=["evento_local", "inicio"], name="sessao_data_hora_unica"),
            models.CheckConstraint(
                condition=Q(termino__isnull=True) | Q(termino__gt=F("inicio")), name="sessao_termino_apos_inicio"
            ),
        ]

    @property
    def evento(self):
        return self.evento_local.evento

    @property
    def local(self):
        return self.evento_local.local


class JanelaVenda(ModeloBase):
    """Controle independente da venda de kits e da venda de ingressos (HU-181, HU-147).

    Aberta agora = evento publicado E (override manual = aberta OU (sem override
    E modo por data E inicio <= agora < fim)). Um "Fechar venda" manual vale até
    alguém abrir de novo ou mudar o modo.
    """

    class Tipo(models.TextChoices):
        KITS = "kits", "Venda de kits"
        INGRESSOS = "ingressos", "Venda de ingressos"

    class Modo(models.TextChoices):
        MANUAL = "manual", "Manual"
        POR_DATA = "por_data", "Por data"

    class Manual(models.TextChoices):
        ABERTA = "aberta", "Aberta manualmente"
        FECHADA = "fechada", "Fechada manualmente"

    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name="janelas_venda")
    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    modo = models.CharField(max_length=10, choices=Modo.choices, default=Modo.MANUAL)
    inicio = models.DateTimeField(null=True, blank=True)
    fim = models.DateTimeField(null=True, blank=True)
    estado_manual = models.CharField(max_length=10, choices=Manual.choices, blank=True)
    # Primeira abertura da venda de ingressos: dispara o e-mail aos titulares de kit (HU-164, HU-181).
    primeira_abertura_em = models.DateTimeField(null=True, blank=True)
    # Motivo de não ter aberto na data agendada (requisito faltando), mostrado no painel.
    bloqueio_motivo = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "janela de venda"
        constraints = [
            models.UniqueConstraint(fields=["evento", "tipo"], name="uma_janela_por_tipo"),
            models.CheckConstraint(
                condition=Q(fim__isnull=True) | Q(inicio__isnull=True) | Q(fim__gt=F("inicio")),
                name="janela_fim_apos_inicio",
            ),
        ]


class Adiamento(ModeloBase):
    """Adiamento com aviso aos participantes (HU-017)."""

    evento = models.ForeignKey(Evento, on_delete=models.PROTECT, related_name="adiamentos")
    motivo = models.TextField(help_text="Vai no e-mail 'Evento adiado'")
    prazo_reembolso_ate = models.DateField()
    estender_validade_cupons = models.BooleanField(default=False)
    participantes_avisados = models.PositiveIntegerField(default=0)
    feito_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+")


class AdiamentoSessao(models.Model):
    adiamento = models.ForeignKey(Adiamento, on_delete=models.CASCADE, related_name="sessoes")
    sessao = models.ForeignKey(Sessao, on_delete=models.PROTECT, related_name="adiamentos")
    inicio_anterior = models.DateTimeField()
    inicio_novo = models.DateTimeField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["adiamento", "sessao"], name="adiamento_sessao_unica")]


class ModeloEvento(ModeloBase):
    """Modelo de evento (HU-013): fotografia das configurações de um evento para criar os próximos.

    ``dados`` guarda o mesmo conteúdo que a duplicação copia (``eventos.copia``):
    descrição, classificação, locais e capacidades, ingressos, e-mails automáticos,
    política própria e imagens (copiadas para ``modelos/``). Mudar o evento de
    origem depois não muda o modelo.
    """

    nome = models.CharField(max_length=120)
    dados = models.JSONField()
    evento_origem = models.ForeignKey(Evento, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    criado_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+")

    class Meta:
        verbose_name = "modelo de evento"
        verbose_name_plural = "modelos de evento"
        ordering = ["nome"]
        constraints = [models.UniqueConstraint(fields=["nome"], name="modelo_evento_nome_unico")]
