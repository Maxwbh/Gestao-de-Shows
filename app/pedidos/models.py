"""Carrinho, pedidos e ingressos emitidos — EP06, EP07, EP13
(HU-050, 051, 055, 056, 060, 120, 122, 163, 165, 168).

Um pedido é de ingressos OU de kits (checkouts e meios de pagamento separados,
HU-007). Cada linha de item é uma unidade: 1 ingresso ou 1 kit. Um pedido de
ingressos pode ter ingressos de várias sessões, do mesmo evento ou de eventos
diferentes (usuário, 09/12/2026): o evento de cada ingresso vem da sessão.
"""
from django.db import models
from django.db.models import F, Q

from comum.models import Dinheiro, ModeloBase


class Carrinho(ModeloBase):
    """Carrinho gravado; do visitante (sessão do navegador) ou da conta (HU-001, HU-165).
    Um carrinho por conta, com ingressos de várias sessões e eventos (HU-050).
    Não reserva lugar: a reserva começa no pedido (HU-050)."""

    usuario = models.ForeignKey("contas.Usuario", on_delete=models.CASCADE, null=True, blank=True, related_name="carrinhos")
    chave_sessao = models.CharField(max_length=64, blank=True, help_text="Visitante sem login")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["usuario"], name="um_carrinho_por_conta"),
            models.CheckConstraint(
                condition=Q(usuario__isnull=False) | ~Q(chave_sessao=""), name="carrinho_tem_dono"
            ),
        ]


class ItemCarrinho(models.Model):
    """Uma linha por ingresso escolhido, de qualquer sessão e evento.
    O cupom é por ingresso e só com login (HU-052, HU-165): pode ser aplicado no
    carrinho ou na finalização; o uso só é reservado ao criar o pedido."""

    carrinho = models.ForeignKey(Carrinho, on_delete=models.CASCADE, related_name="itens")
    sessao = models.ForeignKey("eventos.Sessao", on_delete=models.CASCADE, related_name="+")
    tipo_ingresso = models.ForeignKey("ingressos.TipoIngresso", on_delete=models.CASCADE, related_name="+")
    tipo_entrada = models.ForeignKey("cadastros.TipoEntrada", on_delete=models.PROTECT, related_name="+")
    codigo_cupom = models.CharField(max_length=40, blank=True)
    # O comprador tirou o cupom deste ingresso (D3): "Aplicar a todos" e o cupom do link não o devolvem.
    sem_cupom = models.BooleanField(default=False)


class PedidoQuerySet(models.QuerySet):
    """Transições de estado do pedido (HU-050, HU-120, HU-121).

    Cada transição é um único UPDATE condicional na linha do pedido:
    ``UPDATE pedido SET situacao = :para WHERE id = :id AND situacao = :de [AND prazo]``.
    No PostgreSQL, duas transições concorrentes na mesma linha se serializam: a
    segunda espera o bloqueio da primeira e, quando ela termina, reavalia o
    WHERE com o estado já gravado. Por isso só uma vence (1 linha); a outra
    recebe 0 linhas e segue o seu caminho alternativo. Rodar dentro de
    ``transaction.atomic`` junto com os efeitos da transição (lugares, cupons,
    cobrança, ingressos e o AvisoPagamento), para que tudo valha ou nada valha.

    Quem decide é o estado gravado, não o relógio: um aviso de pagamento que
    chega com o pedido ainda ``aguardando`` confirma, mesmo segundos depois de
    ``pagamento_expira_em``, porque os lugares ainda estão reservados. Depois que
    a expiração foi gravada, todo aviso vai para ``pago_apos_expirar``.
    """

    def iniciar_pagamento(self, pedido_id, pagamento_expira_em, agora):
        """reservado → aguardando, só com a reserva vigente (QR ou link já gerado)."""
        return self.filter(pk=pedido_id, situacao="reservado", reserva_expira_em__gt=agora).update(
            situacao="aguardando", pagamento_expira_em=pagamento_expira_em
        ) == 1

    def confirmar_gratuito(self, pedido_id, agora):
        """reservado → confirmado, total R$ 0,00 recalculado (HU-120)."""
        return self.filter(pk=pedido_id, situacao="reservado", reserva_expira_em__gt=agora, total=0).update(
            situacao="confirmado", confirmado_em=agora
        ) == 1

    def confirmar_pagamento(self, pedido_id, agora):
        """aguardando → confirmado (aviso de pagamento válido)."""
        return self.filter(pk=pedido_id, situacao="aguardando").update(situacao="confirmado", confirmado_em=agora) == 1

    def expirar(self, pedido_id, agora):
        """reservado ou aguardando → expirado, só com o prazo gravado vencido."""
        return self.filter(pk=pedido_id).filter(
            Q(situacao="reservado", reserva_expira_em__lte=agora)
            | Q(situacao="aguardando", pagamento_expira_em__lte=agora)
        ).update(situacao="expirado") == 1

    def registrar_pago_apos_expirar(self, pedido_id):
        """expirado ou cancelado (desistência) → pago_apos_expirar (fila do Financeiro, sem emissão)."""
        return self.filter(pk=pedido_id, situacao__in=["expirado", "cancelado"]).update(situacao="pago_apos_expirar") == 1


class Pedido(ModeloBase):
    objects = PedidoQuerySet.as_manager()

    class Tipo(models.TextChoices):
        INGRESSOS = "ingressos", "Ingressos"
        KITS = "kits", "Kits"

    class Situacao(models.TextChoices):
        RESERVADO = "reservado", "Reservado (checkout, 5 min)"
        AGUARDANDO_PAGAMENTO = "aguardando", "Aguardando pagamento (15 min)"
        CONFIRMADO = "confirmado", "Pago / confirmado"
        EXPIRADO = "expirado", "Pagamento expirado"
        CANCELADO = "cancelado", "Cancelado"
        REEMBOLSADO = "reembolsado", "Reembolsado"
        PARCIALMENTE_REEMBOLSADO = "parcial", "Parcialmente reembolsado"
        PAGO_APOS_EXPIRAR = "pago_apos_expirar", "Pago após expirar (resolução financeira, HU-121)"
        CHARGEBACK = "chargeback", "Contestado no cartão (chargeback, HU-084)"

    class Origem(models.TextChoices):
        ONLINE = "online", "Compra no site"
        SEM_COBRANCA = "sem_cobranca", "Kit emitido sem cobrança (cortesia, HU-035)"
        BILHETERIA = "bilheteria", "Venda na bilheteria (HU-085)"

    numero = models.PositiveBigIntegerField(unique=True, help_text="Número público, ex.: #48213")
    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    origem = models.CharField(max_length=12, choices=Origem.choices, default=Origem.ONLINE)
    comprador = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="pedidos")
    situacao = models.CharField(max_length=20, choices=Situacao.choices, default=Situacao.RESERVADO)
    # Prazos gravados no início: mudanças nas regras valem só para pedidos novos (HU-112).
    reserva_expira_em = models.DateTimeField()
    pagamento_expira_em = models.DateTimeField(null=True, blank=True)
    # Valores do pedido (HU-165). Sem taxa de conveniência (usuário, 11/12/2026).
    subtotal = Dinheiro(default=0)
    desconto = Dinheiro(default=0)
    total = Dinheiro(default=0)
    meio_pagamento = models.CharField(max_length=10, blank=True)
    # Aceite das políticas: uma por evento do pedido, em AceitePolitica (HU-019, HU-172).
    # Aceite das regras do kit (HU-168).
    regras_kit_aceitas_em = models.DateTimeField(null=True, blank=True)
    confirmado_em = models.DateTimeField(null=True, blank=True)
    cancelado_em = models.DateTimeField(null=True, blank=True)
    # Kit emitido sem cobrança: quem emitiu (HU-035).
    emitido_por = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    # Repetir a confirmação devolve o mesmo pedido (HU-120).
    chave_idempotencia = models.CharField(max_length=64, null=True, blank=True, unique=True)
    # Arrependimento, cancelamento e correção vigentes na compra (B7): mudanças nas Regras de venda
    # valem só para pedidos novos. Gravado ao criar o pedido (configuracoes.regras.CONGELADAS).
    regras_compra = models.JSONField(default=dict, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["comprador", "situacao"]),
            models.Index(fields=["situacao", "reserva_expira_em"]),
            models.Index(fields=["situacao", "pagamento_expira_em"]),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(total=F("subtotal") - F("desconto")), name="pedido_total_coerente"),
            models.CheckConstraint(condition=Q(total__gte=0), name="pedido_total_nao_negativo"),
        ]

    def save(self, *args, **kwargs):
        if self._state.adding and not self.regras_compra:
            from configuracoes.regras import retrato

            self.regras_compra = retrato()
        super().save(*args, **kwargs)


class AceitePolitica(models.Model):
    """Aceite da política de cada evento do pedido (HU-019, HU-172). Com ingressos
    de dois eventos, o comprador aceita as duas políticas na finalização."""

    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="aceites")
    versao = models.ForeignKey("cadastros.VersaoTextoLegal", on_delete=models.PROTECT, related_name="+")
    aceito_em = models.DateTimeField()
    ip = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = "aceite de política"
        constraints = [models.UniqueConstraint(fields=["pedido", "versao"], name="um_aceite_por_versao")]


class ItemPedido(ModeloBase):
    """1 ingresso (sessão + tipo de entrada + participante) ou 1 kit."""

    class Tipo(models.TextChoices):
        INGRESSO = "ingresso", "Ingresso"
        KIT = "kit", "Kit"

    class Situacao(models.TextChoices):
        ATIVO = "ativo", "Ativo"
        CANCELADO = "cancelado", "Cancelado"
        REEMBOLSADO = "reembolsado", "Reembolsado"

    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="itens")
    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    situacao = models.CharField(max_length=12, choices=Situacao.choices, default=Situacao.ATIVO)
    # Ingresso.
    sessao = models.ForeignKey("eventos.Sessao", on_delete=models.PROTECT, null=True, blank=True, related_name="itens")
    tipo_ingresso = models.ForeignKey("ingressos.TipoIngresso", on_delete=models.PROTECT, null=True, blank=True, related_name="itens")
    tipo_entrada = models.ForeignKey("cadastros.TipoEntrada", on_delete=models.PROTECT, null=True, blank=True, related_name="+")
    conta_no_maximo_meias = models.BooleanField(default=False, help_text="Cópia da regra no momento da compra")
    participante_nome = models.CharField(max_length=150, blank=True)
    participante_email = models.EmailField(blank=True)
    sem_cupom = models.BooleanField(
        default=False, help_text="O comprador tirou o cupom deste ingresso: não recebe código automaticamente (D3)")
    # Kit.
    kit = models.ForeignKey("kits.Kit", on_delete=models.PROTECT, null=True, blank=True, related_name="vendas")
    # Valores da unidade (preço no momento da compra, HU-161).
    preco_unitario = Dinheiro()
    desconto = Dinheiro(default=0)
    valor_final = Dinheiro()

    class Meta:
        verbose_name = "item do pedido"
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    tipo="ingresso", sessao__isnull=False, tipo_ingresso__isnull=False,
                    tipo_entrada__isnull=False, kit__isnull=True,
                )
                | Q(tipo="kit", kit__isnull=False, sessao__isnull=True, tipo_ingresso__isnull=True),
                name="item_ingresso_ou_kit",
            ),
            models.CheckConstraint(
                condition=Q(valor_final=F("preco_unitario") - F("desconto")),
                name="item_valor_coerente",
            ),
            models.CheckConstraint(condition=Q(valor_final__gte=0), name="item_valor_nao_negativo"),
        ]


class Ingresso(ModeloBase):
    """Ingresso para entrada, com QR Code assinado (HU-056, HU-060, HU-122).

    É também o registro durável da tarefa de emissão (HU-121, HU-122): a
    confirmação do pedido cria, NA MESMA TRANSAÇÃO, um Ingresso por item com
    ``situacao = emitindo`` (código curto e token do QR já definidos). Depois do
    commit (``transaction.on_commit``) a tarefa vai para a fila; se a fila ou o
    worker falharem, a varredura periódica pega os ingressos ``emitindo`` ou
    ``falha`` parados (índice ``situacao, atualizado_em``) e emite de novo, sem
    mudar o código nem o QR. ``item`` é OneToOne: no máximo um ingresso por
    unidade comprada, mesmo com avisos de pagamento repetidos.
    Um ingresso = uma pessoa = uma entrada (HU-070).
    """

    class Situacao(models.TextChoices):
        EMITINDO = "emitindo", "Emitindo ingresso"
        DISPONIVEL = "disponivel", "Disponível"
        USADO = "usado", "Usado"
        CANCELADO = "cancelado", "Cancelado"
        FALHA_EMISSAO = "falha", "Falha na emissão (reprocessar)"

    item = models.OneToOneField(ItemPedido, on_delete=models.PROTECT, related_name="ingresso")
    sessao = models.ForeignKey("eventos.Sessao", on_delete=models.PROTECT, related_name="ingressos")
    codigo_curto = models.CharField(max_length=12, unique=True, help_text="Para a busca manual (HU-071)")
    qr_token = models.CharField(max_length=200, unique=True, help_text="Identificador + assinatura HMAC")
    participante_nome = models.CharField(max_length=150)
    participante_email = models.EmailField()
    eh_meia = models.BooleanField(default=False)
    situacao = models.CharField(max_length=12, choices=Situacao.choices, default=Situacao.EMITINDO)
    emitido_em = models.DateTimeField(null=True, blank=True)
    pdf = models.FileField(upload_to="ingressos/", blank=True)
    tentativas_emissao = models.PositiveSmallIntegerField(default=0)
    erro_emissao = models.TextField(blank=True)
    cancelado_em = models.DateTimeField(null=True, blank=True)
    # 1ª vez que o participante abriu o ingresso, pelo link do e-mail ou pela conta (HU-059).
    aberto_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["sessao", "situacao"]),
            models.Index(fields=["situacao", "atualizado_em"], name="ingresso_emissao_pendente"),
        ]


class CorrecaoParticipante(ModeloBase):
    """Correção de nome e e-mail do participante pelo comprador (HU-061): o histórico do pedido.

    Corrige a mesma pessoa (erro de digitação); o ingresso, o código e o QR continuam os mesmos.
    Trocar por outra pessoa é transferência (HU-062)."""

    ingresso = models.ForeignKey(Ingresso, on_delete=models.PROTECT, related_name="correcoes")
    usuario = models.ForeignKey("contas.Usuario", on_delete=models.PROTECT, related_name="+")
    nome_antes = models.CharField(max_length=150)
    nome_depois = models.CharField(max_length=150)
    email_antes = models.EmailField()
    email_depois = models.EmailField()

    class Meta:
        verbose_name = "correção de participante"
        verbose_name_plural = "correções de participante"
        ordering = ["criado_em", "pk"]
