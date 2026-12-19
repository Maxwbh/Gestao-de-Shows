from django.urls import path

from comunicacao import views as emails

from . import views

app_name = "cadastros"

urlpatterns = [
    path("locais/", views.locais, name="locais"),
    path("locais/novo/", views.local, name="novo_local"),
    path("locais/<int:pk>/", views.local, name="local"),
    path("emails/", emails.lista, name="emails"),
    path("emails/envios/", emails.envios, name="envios"),
    path("emails/<int:pk>/", emails.editar, name="email"),
    path("locais/<int:pk>/situacao/", views.situacao, name="situacao_local"),
]
