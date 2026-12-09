from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import include, path

from comum import views
from eventos import views as eventos

admin.site.site_header = "Gestão de Shows — suporte"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("saude/", views.saude, name="saude"),
    path("entrar/", auth.LoginView.as_view(), name="login"),
    path("sair/", auth.LogoutView.as_view(), name="logout"),
    path("painel/eventos/", include("eventos.urls")),
    path("e/<slug:slug>/", eventos.pagina, name="pagina_evento"),
    path("suporte/", admin.site.urls),
]
# Imagens enviadas: em desenvolvimento o Django serve; em produção, o servidor web (ou armazenamento externo).
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
