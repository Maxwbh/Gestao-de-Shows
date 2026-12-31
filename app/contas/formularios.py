"""Cadastro e login do comprador (HU-001, HU-002)."""
from datetime import timedelta

from django import forms
from django.contrib.auth import authenticate, password_validation
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import F
from django.utils import timezone

from .cpf import cpf_valido, so_digitos
from .models import Usuario

TENTATIVAS_ATE_BLOQUEAR = 5
BLOQUEIO = timedelta(minutes=15)


class CriarContaForm(forms.Form):
    nome = forms.CharField(max_length=150, label="Nome completo")
    email = forms.EmailField(label="E-mail")
    cpf = forms.CharField(max_length=14, label="CPF", help_text=(
        "O CPF fica na sua conta e vai em todos os seus ingressos. Nenhuma tela de compra pede o CPF de novo."))
    celular = forms.CharField(max_length=15, label="Celular com DDD")
    senha = forms.CharField(widget=forms.PasswordInput, label="Senha", help_text=(
        "Mínimo de 8 caracteres. Não use só números, uma senha comum ou algo parecido com seu nome ou e-mail."))
    aceite = forms.BooleanField(label="Li e aceito os Termos de Uso e a Política de Privacidade")
    novidades = forms.BooleanField(required=False, label="Quero receber novidades por e-mail (opcional)")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if Usuario.objects.filter(email=email).exists():
            raise forms.ValidationError("Já existe uma conta com este e-mail. Entre ou recupere a senha.")
        return email

    def clean_cpf(self):
        cpf = so_digitos(self.cleaned_data["cpf"])
        if not cpf_valido(cpf):
            raise forms.ValidationError("CPF inválido. Confira os números.")
        if Usuario.objects.filter(cpf=cpf).exists():
            raise forms.ValidationError("Este CPF já tem uma conta. Entre ou recupere a senha.")
        return cpf

    def clean_celular(self):
        celular = so_digitos(self.cleaned_data["celular"])
        if len(celular) not in (10, 11):
            raise forms.ValidationError("Informe o DDD e o número, por exemplo (31) 98765-4321.")
        return celular

    def clean(self):
        dados = super().clean()
        if dados.get("senha"):
            usuario = Usuario(nome=dados.get("nome", ""), email=dados.get("email", ""))
            try:
                password_validation.validate_password(dados["senha"], usuario)
            except forms.ValidationError as erro:
                self.add_error("senha", erro)
        return dados


def desbloquear(usuario):
    """Senha redefinida pelo link do e-mail: a conta volta a entrar na hora."""
    Usuario.objects.filter(pk=usuario.pk).update(tentativas_login_invalidas=0, bloqueado_ate=None)


class EntrarForm(AuthenticationForm):
    """Login por e-mail e senha, com bloqueio de 15 min após 5 tentativas inválidas (HU-002)."""

    error_messages = {
        "invalid_login": "E-mail ou senha incorretos.",
        "inactive": "Esta conta está desativada.",
        "bloqueado": "Muitas tentativas. Tente de novo em 15 minutos ou redefina a senha.",
    }

    def clean(self):
        email = (self.cleaned_data.get("username") or "").strip().lower()
        senha = self.cleaned_data.get("password")
        if not email or not senha:
            return self.cleaned_data
        agora = timezone.now()
        conta = Usuario.objects.filter(email=email).first()
        if conta and conta.bloqueado_ate and conta.bloqueado_ate > agora:
            raise forms.ValidationError(self.error_messages["bloqueado"], code="bloqueado")
        self.user_cache = authenticate(self.request, username=email, password=senha)
        if self.user_cache is None:
            if conta:
                # Atômico: tentativas em paralelo não passam das 5 (HU-002).
                Usuario.objects.filter(pk=conta.pk).update(tentativas_login_invalidas=F("tentativas_login_invalidas") + 1)
                if Usuario.objects.filter(pk=conta.pk, tentativas_login_invalidas__gte=TENTATIVAS_ATE_BLOQUEAR).update(
                        tentativas_login_invalidas=0, bloqueado_ate=agora + BLOQUEIO):
                    raise forms.ValidationError(self.error_messages["bloqueado"], code="bloqueado")
            raise self.get_invalid_login_error()
        self.confirm_login_allowed(self.user_cache)
        if self.user_cache.tentativas_login_invalidas or self.user_cache.bloqueado_ate:
            self.user_cache.tentativas_login_invalidas, self.user_cache.bloqueado_ate = 0, None
            self.user_cache.save(update_fields=["tentativas_login_invalidas", "bloqueado_ate"])
        return self.cleaned_data


class EntrarSuporteForm(EntrarForm):
    """Login do /suporte/ (admin do Django) com o mesmo bloqueio; só equipe técnica (is_staff)."""

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError("Esta conta não tem acesso ao suporte técnico.", code="invalid_login")
