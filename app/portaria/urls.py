from django.urls import path

from . import views

app_name = "portaria"

urlpatterns = [
    path("", views.lista, name="lista"),
    path("<int:pk>/", views.sessao, name="sessao"),
    path("<int:pk>/ler/", views.ler, name="ler"),
    path("<int:pk>/consultar/<str:chave>/", views.consultar, name="consultar"),
    path("<int:pk>/buscar/", views.buscar, name="buscar"),
    path("<int:pk>/teste/", views.teste, name="teste"),
]
