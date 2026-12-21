"""Tarefas periódicas dos reembolsos (Celery beat)."""
from celery import shared_task


@shared_task
def retomar_devolucoes_pix():
    """Devoluções de Pix em processamento: consulta a Cobranca-API até concluir ou falhar (HU-082)."""
    from .reembolsos import retomar_pix

    return retomar_pix()


@shared_task
def conciliar_ontem():
    """Conciliação automática do dia anterior, com aviso ao Financeiro (HU-083)."""
    from pagamentos.cobranca_api import obter_api

    from .conciliacao import automatica

    return automatica(obter_api()).novas
