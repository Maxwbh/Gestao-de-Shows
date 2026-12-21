from django.urls import path

from . import views

app_name = "bilheteria"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("sessoes/<int:pk>/", views.vender, name="vender"),
    path("vendas/<int:pk>/desfazer/", views.desfazer, name="desfazer"),
]
