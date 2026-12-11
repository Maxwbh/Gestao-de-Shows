from django.urls import path

from . import views

app_name = "cadastros"

urlpatterns = [
    path("locais/", views.locais, name="locais"),
    path("locais/novo/", views.local, name="novo_local"),
    path("locais/<int:pk>/", views.local, name="local"),
    path("locais/<int:pk>/situacao/", views.situacao, name="situacao_local"),
]
