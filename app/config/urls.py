from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import include, path
from django.views.generic import RedirectView

from comum import views
from configuracoes import views_venda
from contas import views as contas
from contas import views_equipe
from contas.formularios import EntrarSuporteForm
from eventos import views as eventos
from pagamentos import views as pagamentos

admin.site.site_header = "Gestão de Shows — suporte"

# /suporte/ usa o mesmo login com bloqueio após 5 tentativas (HU-002).
admin.site.login_form = EntrarSuporteForm

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("saude/", views.saude, name="saude"),
    path("entrar/", contas.Entrar.as_view(), name="login"),
    path("sair/", auth.LogoutView.as_view(), name="logout"),
    path("criar-conta/", contas.criar_conta, name="criar_conta"),
    path("termos/", views_venda.termos, name="termos"),
    path("privacidade/", views_venda.privacidade, name="privacidade"),
    path("conta/confirmar/<str:token>/", contas.confirmar_email, name="confirmar_email"),
    path("convite/<str:token>/", views_equipe.aceitar_convite, name="aceitar_convite"),
    path("acesso/<uidb64>/<token>/", views_equipe.PrimeiroAcesso.as_view(), name="primeiro_acesso"),
    path("conta/perfil/", contas.perfil, name="perfil"),
    path("conta/reenviar-confirmacao/", contas.reenviar_confirmacao, name="reenviar_confirmacao"),
    # Recuperação de senha: link de 1 hora e uso único (HU-002).
    path("senha/", contas.EsqueciSenha.as_view(), name="password_reset"),
    path("senha/enviada/", auth.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path("senha/<uidb64>/<token>/", contas.NovaSenha.as_view(), name="password_reset_confirm"),
    path("senha/pronta/", contas.SenhaPronta.as_view(), name="password_reset_complete"),
    path("painel/eventos/", include("eventos.urls")),
    path("portaria/", include("portaria.urls")),
    path("bilheteria/", include("bilheteria.urls")),
    path("painel/cadastros/", include("cadastros.urls")),
    path("painel/cupons/", include("cupons.urls")),
    path("painel/configuracoes/", include("configuracoes.urls")),
    path("painel/financeiro/", include("financeiro.urls")),
    path("painel/incentivo/", include("incentivo.urls")),
    path("incentivo/", include("incentivo.urls_publicas")),
    path("e/<slug:slug>/", eventos.pagina, name="pagina_evento"),
    path("e/<slug:slug>/kits/", eventos.pagina_kits, name="pagina_kits"),
    path("VendaKit/", eventos.venda_kits, name="venda_kits"),
    path("vendakit/", RedirectView.as_view(pattern_name="venda_kits", permanent=True)),
    path("", include("pedidos.urls")),
    path("pagamentos/aviso/pix/", pagamentos.aviso_pix, name="aviso_pix"),
    path("suporte/", admin.site.urls),
]
# Imagens enviadas: em desenvolvimento o Django serve; na VPS, o Caddy (só as pastas públicas). Sem servidor
# web na frente (Render), MIDIA_PELO_DJANGO liga a view que serve só as pastas públicas, do disco ou do Storage.
if settings.MIDIA_PELO_DJANGO:
    urlpatterns += [path("media/<path:caminho>", views.midia_publica, name="midia_publica")]
else:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
