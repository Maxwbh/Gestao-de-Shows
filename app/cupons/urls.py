from django.urls import path

from . import views

app_name = "cupons"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("novo/", views.cupom, name="novo"),
    path("desempenho/", views.desempenho, name="desempenho"),
    path("<int:pk>/", views.cupom, name="editar"),
    path("<int:pk>/acao/", views.acao, name="acao"),
    path("lotes/novo/", views.novo_lote, name="novo_lote"),
    path("lotes/<int:pk>/", views.lote, name="lote"),
]
