from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render


def inicio(request):
    """B01: vitrine do MVP, sem busca nem filtros (HU-040). Só publicados, públicos e com sessão futura."""
    from django.db.models import Min
    from django.utils import timezone

    from eventos.models import Evento, ImagemEvento

    agora = timezone.now()
    eventos = list(
        Evento.objects.filter(status=Evento.Status.PUBLICADO, visibilidade=Evento.Visibilidade.PUBLICO,
                              locais__sessoes__inicio__gt=agora, locais__sessoes__ativa=True)
        .annotate(proxima=Min("locais__sessoes__inicio")).order_by("proxima")
    )
    capas = {i.evento_id: i for i in ImagemEvento.objects.filter(evento__in=eventos, ordem=0)}
    for e in eventos:
        e.capa = capas.get(e.pk)
    return render(request, "comum/inicio.html", {"eventos": eventos})


def saude(request):
    """Usada pelo Docker Compose e pelo monitor externo: responde 200 se o banco responde."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"situacao": "ok"})
