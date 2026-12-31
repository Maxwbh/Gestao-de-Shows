from django.urls import path

from comunicacao import views as emails
from kits import views as kits

from . import views, views_modelos, views_politica, views_situacao

app_name = "eventos"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("novo/", views.basico, name="novo"),
    path("modelos/", views_modelos.modelos, name="modelos"),
    path("modelos/<int:modelo>/usar/", views_modelos.usar_modelo, name="usar_modelo"),
    path("modelos/<int:modelo>/excluir/", views_modelos.excluir_modelo, name="excluir_modelo"),
    path("<int:pk>/duplicar/", views_modelos.duplicar, name="duplicar"),
    path("<int:pk>/salvar-modelo/", views_modelos.salvar_modelo, name="salvar_modelo"),
    path("<int:pk>/assistente/1/", views.basico, name="basico"),
    path("<int:pk>/assistente/2/", views.data_e_local, name="data_e_local"),
    path("<int:pk>/assistente/3/", views.ingresso, name="ingresso"),
    path("<int:pk>/assistente/4/", views.revisar, name="revisar"),
    path("<int:pk>/assistente/4/efeito/", views.efeito, name="efeito"),
    path("<int:pk>/assistente/4/cupom/", views.cupom, name="cupom"),
    path("<int:pk>/assistente/4/cupom/<int:cupom_pk>/", views.cupom, name="editar_cupom"),
    path("<int:pk>/painel/", views.painel, name="painel"),
    path("<int:pk>/painel/vendas/", views.vendas, name="vendas"),
    path("<int:pk>/painel/participantes/", views.participantes, name="participantes"),
    path("<int:pk>/painel/cortesias/", views.cortesias, name="cortesias"),
    path("<int:pk>/painel/portaria/", views.portaria, name="portaria"),
    path("<int:pk>/painel/portaria/entrada/<int:entrada>/desfazer/", views.desfazer_entrada, name="desfazer_entrada"),
    path("<int:pk>/painel/portaria/relatorio/", views.relatorio_checkin, name="relatorio_checkin"),
    path("<int:pk>/painel/bordero/", views.bordero, name="bordero"),
    path("<int:pk>/painel/kits/", kits.lista, name="kits"),
    path("<int:pk>/painel/kits/novo/", kits.editar, name="kit_novo"),
    path("<int:pk>/painel/kits/<int:kit>/", kits.editar, name="kit_editar"),
    path("<int:pk>/painel/kits/<int:kit>/definir/<int:item>/", kits.definir, name="kit_definir"),
    path("<int:pk>/painel/kits/<int:kit>/emitir/", kits.emitir, name="kit_emitir"),
    path("<int:pk>/painel/situacao/", views_situacao.situacao, name="situacao"),
    path("<int:pk>/painel/comunicacoes/", emails.do_evento, name="comunicacoes"),
    path("<int:pk>/painel/politica/", views_politica.politica, name="politica"),
    path("<int:pk>/painel/adiar/", views_situacao.adiar, name="adiar"),
    path("<int:pk>/painel/cancelar/", views_situacao.cancelar, name="cancelar"),
    path("<int:pk>/publicado/", views.publicado, name="publicado"),
    path("<int:pk>/previa/", views.previa, name="previa"),
    path("<int:pk>/previa/kits/", views.previa_kits, name="previa_kits"),
]
