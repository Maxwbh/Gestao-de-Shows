from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path

from comum import views

admin.site.site_header = "Gestão de Shows — suporte"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("saude/", views.saude, name="saude"),
    path("entrar/", auth.LoginView.as_view(), name="login"),
    path("sair/", auth.LogoutView.as_view(), name="logout"),
    path("suporte/", admin.site.urls),
]
