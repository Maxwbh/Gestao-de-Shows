"""Cobranças na Cobranca-API e avisos de pagamento — EP06 e EP13
(HU-053, 054, 057, 121).
"""
from django.db import models
from django.db.models import Q

from comum.models import Dinheiro, MeioPagamento, ModeloBase


class Cobranca(ModeloBase):
    """Pix dinâmico, link de pagamento do C6 (cartão) ou boleto (Release 2).

    Expira com o prazo para pagar (padrão 15 min, HU-050); ao expirar, o Pix ou
    o link é cancelado na Cobranca-API.

    Criação (HU-053, HU-121): a linha nasce ``criando`` com o ``id_externo``
    (txid) gerado aqui, ANTES de chamar a API, e é gravada (commit) antes da
    chamada. A chamada usa esse txid (criação idempotente por txid), então
    repetir depois de timeout não cria uma segunda cobrança no banco. Sucesso →
    ``criada`` e o pedido passa a ``aguardando``. Recusa → ``falhou`` e o pedido
    segue ``reservado``. Timeout ou erro 5xx → continua ``criando``: a nova
    tentativa e a varredura consultam ou repetem com o mesmo txid. Enquanto não
    há QR, vale o prazo da reserva (``Pedido.reserva_expira_em``).
    """

    class Situacao(models.TextChoices):
        CRIANDO = "criando", "Criando na Cobranca-API"
        CRIADA = "criada", "Aguardando pagamento"
        PAGA = "paga", "Paga"
        EXPIRADA = "expirada", "Expirada"
        CANCELADA = "cancelada", "Cancelada"
        FALHOU = "falhou", "Falhou ao criar"

    pedido = models.ForeignKey("pedidos.Pedido", on_delete=models.PROTECT, related_name="cobrancas")
    meio = models.CharField(max_length=10, choices=MeioPagamento.choices)
    valor = Dinheiro(help_text="Valor do pedido")
    # Cartão (HU-007, HU-054): parcelas e total com acréscimo calculado.
    parcelas = models.PositiveSmallIntegerField(default=1)
    acrescimo = Dinheiro(default=0)
    valor_cobrado = Dinheiro(help_text="valor + acréscimo")
    # Identificadores e dados da Cobranca-API.
    id_externo = models.CharField(max_length=80, unique=True, help_text="txid do Pix, id do link ou do boleto")
    pix_copia_e_cola = models.TextField(blank=True)
    link_pagamento = models.URLField(max_length=500, blank=True)
    id_link = models.CharField(max_length=80, blank=True, db_index=True,
                               help_text="Cartão: id do link no banco, que vem no aviso checkout.*")
    linha_digitavel = models.CharField(max_length=60, blank=True, help_text="Boleto, Release 2")
    expira_em = models.DateTimeField()
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.CRIANDO)
    tentativas = models.PositiveSmallIntegerField(default=0, help_text="Chamadas de criação à API")
    erro = models.TextField(blank=True, help_text="Último erro ou motivo da recusa")
    pago_em = models.DateTimeField(null=True, blank=True)
    valor_pago = Dinheiro(null=True, blank=True)

    class Meta:
        verbose_name = "cobrança"
        indexes = [models.Index(fields=["situacao", "atualizado_em"], name="cobranca_criando_parada")]
        constraints = [
            # Uma cobrança em aberto por pedido: criando ou criada (não abre outra no timeout).
            models.UniqueConstraint(
                fields=["pedido"], condition=Q(situacao__in=["criando", "criada"]), name="uma_cobranca_aberta_por_pedido"
            ),
            models.CheckConstraint(condition=Q(parcelas__gte=1, parcelas__lte=12), name="cobranca_parcelas_1_a_12"),
        ]


class AvisoPagamento(models.Model):
    """Evento assinado (HMAC) recebido da Cobranca-API (HU-121).

    A chave única impede processar o mesmo aviso duas vezes; avisos duplicados
    ou fora de ordem ficam registrados com o resultado.

    O aviso é gravado NA MESMA TRANSAÇÃO da transição do pedido e dos seus
    efeitos (``pagamentos.servicos.processar_aviso``): se algo falhar, nada fica
    gravado, a resposta é erro e a Cobranca-API reenvia. Um reenvio do mesmo
    aviso esbarra na chave única e devolve o resultado já gravado, sem mudar nada.
    """

    class Resultado(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        PROCESSADO = "processado", "Processado"
        DUPLICADO = "duplicado", "Duplicado (ignorado)"
        DIVERGENTE = "divergente", "Divergente (valor, moeda ou identificador)"
        APOS_EXPIRAR = "apos_expirar", "Pago após expirar (fila financeira)"
        ASSINATURA_INVALIDA = "assinatura_invalida", "Assinatura inválida"

    chave_evento = models.CharField(max_length=120, unique=True)
    tipo = models.CharField(max_length=60)
    cobranca = models.ForeignKey(Cobranca, on_delete=models.PROTECT, null=True, blank=True, related_name="avisos")
    payload = models.JSONField()
    assinatura_valida = models.BooleanField()
    recebido_em = models.DateTimeField(auto_now_add=True)
    processado_em = models.DateTimeField(null=True, blank=True)
    resultado = models.CharField(max_length=20, choices=Resultado.choices, default=Resultado.PENDENTE)
    detalhe = models.TextField(blank=True)

    class Meta:
        verbose_name = "aviso de pagamento"
        verbose_name_plural = "avisos de pagamento"


class RecorrenciaPix(ModeloBase):
    """Pix Automático do BACEN no kit (HU-184): o vínculo de recorrência (``rec``).

    Jornada 3: a 1ª parcela é a ``cobranca`` (Pix imediato) e o mesmo QR autoriza a
    recorrência no app do banco do comprador. As parcelas seguintes são ``ParcelaPix``,
    agendadas no banco (``cobr``) 3 dias antes de cada vencimento.
    """

    class Situacao(models.TextChoices):
        CRIANDO = "criando", "Criando no banco"
        AGUARDANDO = "aguardando", "Aguardando a 1ª parcela"
        ATIVA = "ativa", "Ativa"
        CONCLUIDA = "concluida", "Concluída"
        CANCELADA = "cancelada", "Cancelada"
        FALHOU = "falhou", "Falhou ao criar"

    cobranca = models.OneToOneField(Cobranca, on_delete=models.PROTECT, related_name="recorrencia")
    pedido = models.ForeignKey("pedidos.Pedido", on_delete=models.PROTECT, related_name="recorrencias")
    id_rec = models.CharField(max_length=40, blank=True, db_index=True, help_text="idRec do BACEN")
    loc = models.CharField(max_length=40, blank=True, help_text="id do locrec")
    parcelas = models.PositiveSmallIntegerField()
    valor_primeira = Dinheiro()
    valor_parcela = Dinheiro()
    data_inicial = models.DateField()
    data_final = models.DateField()
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.CRIANDO)
    cancelada_pelo_pagador = models.BooleanField(default=False)
    erro = models.TextField(blank=True)

    class Meta:
        verbose_name = "recorrência do Pix Automático"
        constraints = [models.CheckConstraint(condition=Q(parcelas__gte=2, parcelas__lte=6), name="recorrencia_2_a_6")]


class ParcelaPix(ModeloBase):
    """Parcela 2 em diante do Pix Automático (HU-184). A 1ª é a cobrança da recorrência."""

    class Situacao(models.TextChoices):
        AGENDADA = "agendada", "Agendada"
        ENVIADA = "enviada", "Enviada ao banco"
        PAGA = "paga", "Paga"
        EM_ATRASO = "atraso", "Em atraso"
        CANCELADA = "cancelada", "Cancelada"

    recorrencia = models.ForeignKey(RecorrenciaPix, on_delete=models.CASCADE, related_name="parcelas_pix")
    numero = models.PositiveSmallIntegerField()
    valor = Dinheiro()
    vencimento = models.DateField()
    txid = models.CharField(max_length=35, unique=True, help_text="txid do cobr no banco")
    situacao = models.CharField(max_length=10, choices=Situacao.choices, default=Situacao.AGENDADA)
    enviada_em = models.DateTimeField(null=True, blank=True)
    paga_em = models.DateTimeField(null=True, blank=True)
    tentativas = models.PositiveSmallIntegerField(default=0)
    erro = models.TextField(blank=True)
    # Parcela em atraso paga com um Pix comum ("Pagar parcela com Pix").
    txid_avulso = models.CharField(max_length=35, blank=True, db_index=True)
    pix_copia_e_cola = models.TextField(blank=True)
    pix_expira_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "parcela do Pix Automático"
        ordering = ["recorrencia", "numero"]
        constraints = [
            models.UniqueConstraint(fields=["recorrencia", "numero"], name="parcela_unica_na_recorrencia"),
            models.CheckConstraint(condition=Q(numero__gte=2, numero__lte=6), name="parcela_2_a_6"),
        ]
