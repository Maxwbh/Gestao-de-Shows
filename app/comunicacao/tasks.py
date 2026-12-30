from celery import shared_task


@shared_task
def retomar_avisos():
    """Avisos aos titulares de kit que falharam ou ficaram pendentes (HU-015, HU-164)."""
    from .avisos import retomar
    from .lembretes import retomar_transacionais

    return retomar() + retomar_transacionais()


@shared_task
def enviar_agendadas():
    """Comunicações automáticas dos eventos que já venceram (HU-091)."""
    from .agendadas import varrer

    return varrer()


@shared_task
def lembrar_usos_kit():
    """Titulares de kit com usos: 7 e 1 dia antes do fim das vendas de ingressos (HU-164)."""
    from .lembretes import lembrar_usos_kit

    return lembrar_usos_kit()


@shared_task
def lembrar_desconto_pendente():
    """Produtora: 7 e 1 dia antes da abertura agendada da venda de ingressos com desconto de kit a definir (HU-162)."""
    from .lembretes import lembrar_desconto_pendente

    return lembrar_desconto_pendente()
