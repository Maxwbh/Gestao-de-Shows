from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render


def inicio(request):
    """B01: vitrine do MVP, sem busca nem filtros (HU-040). Só publicados e públicos, com sessão futura;
    depois deles, os só idealizados (venda dos kits, data e local a definir)."""
    from django.db.models import Min
    from django.utils import timezone

    from eventos.models import Evento, ImagemEvento, Sessao

    agora = timezone.now()
    publicos = Evento.objects.filter(status=Evento.Status.PUBLICADO, visibilidade=Evento.Visibilidade.PUBLICO)
    eventos = list(
        publicos.filter(locais__sessoes__inicio__gt=agora, locais__sessoes__ativa=True)
        .annotate(proxima=Min("locais__sessoes__inicio")).order_by("proxima")
    )
    com_sessao = Sessao.objects.values("evento_local__evento_id")
    eventos += list(publicos.exclude(pk__in=com_sessao).order_by("publicado_em", "pk"))
    capas = {i.evento_id: i for i in ImagemEvento.objects.filter(evento__in=eventos, ordem=0)}
    for e in eventos:
        e.capa = capas.get(e.pk)
    return render(request, "comum/inicio.html", {"eventos": eventos})


def saude(request):
    """Usada pelo Docker Compose e pelo monitor externo: responde 200 se o banco responde."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"situacao": "ok"})
