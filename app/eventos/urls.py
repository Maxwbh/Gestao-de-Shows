from django.urls import path

from . import views

app_name = "eventos"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("novo/", views.basico, name="novo"),
    path("<int:pk>/assistente/1/", views.basico, name="basico"),
    path("<int:pk>/assistente/2/", views.data_e_local, name="data_e_local"),
    path("<int:pk>/assistente/3/", views.ingresso, name="ingresso"),
    path("<int:pk>/assistente/4/", views.revisar, name="revisar"),
    path("<int:pk>/assistente/4/efeito/", views.efeito, name="efeito"),
    path("<int:pk>/assistente/4/cupom/", views.cupom, name="cupom"),
    path("<int:pk>/assistente/4/cupom/<int:cupom_pk>/", views.cupom, name="editar_cupom"),
    path("<int:pk>/painel/", views.painel, name="painel"),
    path("<int:pk>/painel/participantes/", views.participantes, name="participantes"),
    path("<int:pk>/painel/cortesias/", views.cortesias, name="cortesias"),
    path("<int:pk>/painel/portaria/", views.portaria, name="portaria"),
    path("<int:pk>/publicado/", views.publicado, name="publicado"),
    path("<int:pk>/previa/", views.previa, name="previa"),
]
