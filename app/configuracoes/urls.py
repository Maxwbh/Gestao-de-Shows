from django.urls import path

from . import views

app_name = "configuracoes"

urlpatterns = [
    path("produtora/", views.produtora, name="produtora"),
    path("conta-de-recebimento/", views.conta_recebimento, name="conta_recebimento"),
]
