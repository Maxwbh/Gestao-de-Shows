"""Tarefas periódicas da compra (Celery beat)."""
from celery import shared_task
from django.db.models import Q
from django.utils import timezone

from pagamentos.cobranca_api import obter_api
from pagamentos.servicos import expirar_pedido

from .models import Pedido


@shared_task
def expirar_vencidos():
    """Reservas de 5 min e Pix de 15 min vencidos: devolve lugares e usos de cupom (HU-050, HU-053)."""
    agora = timezone.now()
    vencidos = Pedido.objects.filter(
        Q(situacao=Pedido.Situacao.RESERVADO, reserva_expira_em__lte=agora)
        | Q(situacao=Pedido.Situacao.AGUARDANDO_PAGAMENTO, pagamento_expira_em__lte=agora)
    ).values_list("pk", flat=True)[:500]
    api = obter_api()
    return sum(expirar_pedido(pk, agora, api) for pk in vencidos)
