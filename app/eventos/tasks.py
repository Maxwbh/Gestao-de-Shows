from celery import shared_task
from django.utils import timezone

from . import publicacao


@shared_task
def publicar_agendados():
    """Publica os eventos agendados cuja hora chegou (HU-147). Roda a cada minuto no beat."""
    return publicacao.publicar_agendados(timezone.now())


@shared_task
def abrir_vendas_agendadas():
    """Registra a 1ª abertura das vendas de ingressos por data e avisa os titulares de kit (HU-181)."""
    return publicacao.abrir_vendas_agendadas(timezone.now())


@shared_task
def realizar_passados():
    """Marca como Realizado o evento cuja última sessão já passou (HU-011). Roda de hora em hora."""
    from . import situacao

    return situacao.realizar_passados(timezone.now())


@shared_task
def avisar_adiamento(adiamento_id):
    """E-mail "Evento adiado" a participantes, compradores e titulares de kit (HU-017)."""
    from . import situacao

    return situacao.avisar_adiamento(adiamento_id)


@shared_task
def cancelar_evento_depois(evento_id, usuario_id, destinos):
    """Depois do cancelamento (HU-018): reembolsos, cupons cancelados e o e-mail "Evento cancelado"."""
    from pagamentos.cobranca_api import obter_api

    from . import situacao

    feitos = situacao.reembolsar_cancelado(evento_id, usuario_id, obter_api())
    situacao.avisar_cancelamento(evento_id, destinos)
    return feitos
