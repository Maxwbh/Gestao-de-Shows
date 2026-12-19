from django.urls import path

from contas import views_equipe as equipe

from . import views

app_name = "configuracoes"

urlpatterns = [
    path("produtora/", views.produtora, name="produtora"),
    path("conta-de-recebimento/", views.conta_recebimento, name="conta_recebimento"),
    path("equipe/", equipe.lista, name="equipe"),
    path("equipe/convidar/", equipe.convidar, name="equipe_convidar"),
    path("equipe/<int:pk>/", equipe.membro, name="equipe_membro"),
    path("equipe/convites/<int:pk>/", equipe.convite_acao, name="equipe_convite"),
]
