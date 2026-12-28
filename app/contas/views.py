"""Telas da conta do comprador: criar conta, entrar e confirmar e-mail (HU-001, HU-002, B04)."""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import redirect, render, resolve_url
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from cadastros.models import TextoLegal, VersaoTextoLegal
from privacidade.models import Consentimento

from .formularios import CriarContaForm, EntrarForm
from .models import Usuario

SAL_CONFIRMACAO = "contas.confirmar-email"
VALIDADE_CONFIRMACAO = 3 * 24 * 60 * 60


VOLTAR_APOS_CONFIRMAR = "voltar_apos_confirmar"


def _destino(request, padrao="inicio"):
    proximo = request.POST.get("next") or request.GET.get("next") or ""
    if url_has_allowed_host_and_scheme(proximo, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return proximo
    return reverse(padrao)


def _da_compra(request):
    """O acesso começou no carrinho? Então os botões dizem "e voltar à compra" (APP-22, APP-30)."""
    proximo = request.POST.get("next") or request.GET.get("next") or ""
    return proximo.startswith(reverse("pedidos:carrinho"))


def _contexto_acesso(request):
    from pedidos.carrinho import contexto_da_compra

    proximo = request.POST.get("next") or request.GET.get("next") or ""
    motivo = request.POST.get("motivo") or request.GET.get("motivo", "")
    da_compra = _da_compra(request)
    return {
        "next": proximo, "motivo": motivo, "da_compra": da_compra,
        "compra": contexto_da_compra(request) if da_compra else None,
    }


def _ip(request):
    return request.META.get("REMOTE_ADDR")


def enviar_confirmacao(request, usuario):
    token = signing.dumps(usuario.pk, salt=SAL_CONFIRMACAO)
    link = request.build_absolute_uri(reverse("confirmar_email", args=[token]))
    send_mail(
        "Confirme seu e-mail — Gestão de Shows",
        f"Olá, {usuario.nome}.\n\nConfirme seu e-mail para comprar ingressos:\n{link}\n\n"
        "O link vale por 3 dias. Se você não criou esta conta, ignore esta mensagem.",
        None, [usuario.email],
    )


class Entrar(auth.LoginView):
    """B04: entrar, com o carrinho guardado (HU-001, HU-002)."""

    authentication_form = EntrarForm
    template_name = "registration/login.html"

    def get_default_redirect_url(self):
        """Sem ?next: a equipe vai para a tela do seu perfil (a Portaria, direto ao check-in, P04); o comprador, à vitrine."""
        from .permissoes import inicio_da_equipe

        inicio = inicio_da_equipe(self.request.user)
        return resolve_url(inicio) if inicio else super().get_default_redirect_url()

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto.update(_contexto_acesso(self.request))
        return contexto


def criar_conta(request):
    """B04: cadastro do comprador. Entra na hora e envia o link de confirmação (HU-001)."""
    # Vindo do e-mail do ingresso, o cadastro já chega com o e-mail do participante (HU-067).
    form = CriarContaForm(request.POST or None, initial={"email": request.GET.get("email", "")[:254]})
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        with transaction.atomic():
            usuario = Usuario.objects.create_user(d["email"], d["senha"], nome=d["nome"].strip(), cpf=d["cpf"], celular=d["celular"])
            for tipo in (TextoLegal.TERMOS_DE_USO, TextoLegal.PRIVACIDADE):
                versao = VersaoTextoLegal.objects.filter(tipo=tipo, evento=None, situacao="publicada").first()
                Consentimento.objects.create(usuario=usuario, tipo=tipo, versao=versao, concedido=True, ip=_ip(request))
            Consentimento.objects.create(
                usuario=usuario, tipo=Consentimento.Tipo.MARKETING_EMAIL, concedido=d["novidades"], ip=_ip(request)
            )
        login(request, usuario, backend="django.contrib.auth.backends.ModelBackend")
        enviar_confirmacao(request, usuario)
        messages.success(request, f"Conta criada. Enviamos um link de confirmação para {usuario.email}.")
        destino = _destino(request)
        # Confirmando no mesmo navegador, a pessoa volta para o que estava comprando (validação com pessoas, CO1).
        request.session[VOLTAR_APOS_CONFIRMAR] = destino
        return redirect(destino)
    return render(request, "contas/criar_conta.html", {"form": form, **_contexto_acesso(request)})


class EsqueciSenha(auth.PasswordResetView):
    """Recuperar a senha sem perder a compra: guarda o destino na sessão do navegador (APP-22)."""

    def dispatch(self, request, *args, **kwargs):
        proximo = request.GET.get("next") or request.POST.get("next") or ""
        if proximo and url_has_allowed_host_and_scheme(proximo, allowed_hosts={request.get_host()}):
            request.session["voltar_para"] = proximo
            request.session["voltar_motivo"] = request.GET.get("motivo") or request.POST.get("motivo") or ""
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto.update(_contexto_acesso(self.request))
        return contexto


class NovaSenha(auth.PasswordResetConfirmView):
    """Trocar a senha pelo link também tira o bloqueio de 15 minutos (HU-002)."""

    def form_valid(self, form):
        from .formularios import desbloquear

        resposta = super().form_valid(form)
        desbloquear(form.user)
        return resposta


class SenhaPronta(auth.PasswordResetCompleteView):
    """Depois de trocar a senha, Entrar volta para a compra quando ela começou no carrinho."""

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["next"] = self.request.session.get("voltar_para", "")
        contexto["motivo"] = self.request.session.get("voltar_motivo", "")
        contexto["da_compra"] = contexto["next"].startswith(reverse("pedidos:carrinho"))
        return contexto


def confirmar_email(request, token):
    try:
        pk = signing.loads(token, salt=SAL_CONFIRMACAO, max_age=VALIDADE_CONFIRMACAO)
    except signing.SignatureExpired:
        return render(request, "contas/confirmar_email.html", {"erro": "Este link expirou. Entre e peça um novo."}, status=400)
    except signing.BadSignature:
        return render(request, "contas/confirmar_email.html", {"erro": "Link inválido."}, status=400)
    Usuario.objects.filter(pk=pk, email_confirmado_em__isnull=True).update(email_confirmado_em=timezone.now())
    messages.success(request, "E-mail confirmado. Você já pode comprar.")
    voltar = request.session.pop(VOLTAR_APOS_CONFIRMAR, "")
    if request.user.is_authenticated and request.user.pk == pk and voltar and url_has_allowed_host_and_scheme(
            voltar, allowed_hosts={request.get_host()}, require_https=request.is_secure()) and voltar != reverse("inicio"):
        return redirect(voltar)
    return redirect("pedidos:carrinho")


@login_required
@require_POST
def reenviar_confirmacao(request):
    if request.user.email_confirmado_em is None:
        enviar_confirmacao(request, request.user)
        messages.success(request, f"Enviamos um novo link para {request.user.email}.")
    return redirect(_destino(request, "pedidos:carrinho"))


@login_required
def perfil(request):
    """Perfil e segurança (MS-UX13): nome, funções e troca de senha, no mesmo lugar para todos."""
    from django.contrib.auth import update_session_auth_hash
    from django.contrib.auth.forms import PasswordChangeForm

    from .contexto import _areas
    from .equipe import auditar

    usuario = request.user
    senha = PasswordChangeForm(usuario)
    erro_nome = ""
    if request.method == "POST":
        if request.POST.get("acao") == "senha":
            senha = PasswordChangeForm(usuario, request.POST)
            if senha.is_valid():
                senha.save()
                update_session_auth_hash(request, senha.user)
                auditar(usuario, "conta.senha_alterada", "usuario", usuario.pk)
                messages.success(request, "Senha alterada. As outras sessões abertas foram encerradas.")
                return redirect("perfil")
        else:
            nome = " ".join(request.POST.get("nome", "").split())[:150]
            if len(nome) < 2:
                erro_nome = "Informe o seu nome."
            else:
                if nome != usuario.nome:
                    usuario.nome = nome
                    usuario.save(update_fields=["nome"])
                    auditar(usuario, "conta.nome_alterado", "usuario", usuario.pk)
                messages.success(request, "Dados salvos.")
                return redirect("perfil")
    no_painel = any(chave == "painel" for chave, _, _ in _areas(usuario))
    return render(request, "contas/perfil.html", {
        "base": "painel/base.html" if no_painel else "base.html", "senha": senha, "erro_nome": erro_nome,
        "nome": request.POST.get("nome", usuario.nome) if erro_nome else usuario.nome,
    })
