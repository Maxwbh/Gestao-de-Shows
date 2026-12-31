"""Páginas sem login: ingressos do lote da entidade (HU-193) e inscrição na ação formativa (HU-196)."""
from django.urls import path

from . import views_b

app_name = "incentivo_pub"

urlpatterns = [
    path("l/<str:chave>/", views_b.lote_publico, name="lote"),
    path("a/<str:chave>/", views_b.acao_publica, name="acao"),
]
