from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render


def inicio(request):
    return render(request, "comum/inicio.html")


def saude(request):
    """Usada pelo Docker Compose e pelo monitor externo: responde 200 se o banco responde."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"situacao": "ok"})
