from django.urls import path

from . import views, views_painel

app_name = "financeiro"

urlpatterns = [
    path("", views_painel.recebimentos, name="recebimentos"),
    path("reembolsos/", views.lista, name="reembolsos"),
    path("reembolsos/novo/", views.novo, name="reembolso_novo"),
    path("reembolsos/<int:pk>/", views.detalhe, name="reembolso"),
    path("reembolsos/<int:pk>/comprovante/", views.comprovante, name="comprovante"),
]
