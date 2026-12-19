from django.urls import path

from . import views

app_name = "financeiro"

urlpatterns = [
    path("reembolsos/", views.lista, name="reembolsos"),
    path("reembolsos/novo/", views.novo, name="reembolso_novo"),
    path("reembolsos/<int:pk>/", views.detalhe, name="reembolso"),
    path("reembolsos/<int:pk>/comprovante/", views.comprovante, name="comprovante"),
]
