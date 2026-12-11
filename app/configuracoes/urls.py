from django.urls import path

from . import views

app_name = "configuracoes"

urlpatterns = [
    path("produtora/", views.produtora, name="produtora"),
]
