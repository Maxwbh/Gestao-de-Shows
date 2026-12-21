from django.urls import path

from . import views, views_chargeback, views_conciliacao, views_painel

app_name = "financeiro"

urlpatterns = [
    path("", views_painel.recebimentos, name="recebimentos"),
    path("reembolsos/", views.lista, name="reembolsos"),
    path("reembolsos/novo/", views.novo, name="reembolso_novo"),
    path("reembolsos/<int:pk>/", views.detalhe, name="reembolso"),
    path("reembolsos/<int:pk>/comprovante/", views.comprovante, name="comprovante"),
    path("conciliacao/", views_conciliacao.conciliacao, name="conciliacao"),
    path("conciliacao/<int:pk>/resolver/", views_conciliacao.resolver, name="resolver_divergencia"),
    path("chargebacks/", views_chargeback.lista, name="chargebacks"),
    path("chargebacks/novo/", views_chargeback.novo, name="chargeback_novo"),
    path("chargebacks/<int:pk>/", views_chargeback.detalhe, name="chargeback"),
]
