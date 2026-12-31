from django.urls import path

from contas import views_equipe as equipe

from . import views, views_venda

app_name = "configuracoes"

urlpatterns = [
    path("produtora/", views.produtora, name="produtora"),
    path("conta-de-recebimento/", views.conta_recebimento, name="conta_recebimento"),
    path("componentes/", views.componentes, name="componentes"),
    path("regras-de-venda/", views_venda.regras_venda, name="regras_venda"),
    path("textos/", views_venda.textos_lista, name="textos"),
    path("carteira-digital/", views_venda.carteira, name="carteira"),
    path("textos/<slug:slug>/", views_venda.texto, name="texto"),
    path("equipe/", equipe.lista, name="equipe"),
    path("equipe/novo/", equipe.novo, name="equipe_novo"),
    path("equipe/convidar/", equipe.convidar, name="equipe_convidar"),  # endereço antigo: leva ao Novo usuário
    path("equipe/<int:pk>/", equipe.membro, name="equipe_membro"),
    path("equipe/<int:pk>/liberar/", equipe.liberar, name="equipe_liberar"),
    path("equipe/<int:pk>/desativar/", equipe.desativar, name="equipe_desativar"),
    path("equipe/convites/<int:pk>/", equipe.convite_acao, name="equipe_convite"),
]
