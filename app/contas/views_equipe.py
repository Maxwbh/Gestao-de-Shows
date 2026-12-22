"""Configurações › Usuários (S06, HU-004): cadastro direto, edição e suspensão. Só o Administrador (HU-005).

Os endereços do convite antigo continuam existindo só para explicar que não valem mais."""
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import views as auth
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST

from eventos.models import Evento

from . import equipe
from .models import MembroEquipe, Perfil, Usuario
from .permissoes import exige
from .tokens import primeiro_acesso


def _eventos():
    return Evento.objects.exclude(status=Evento.Status.CANCELADO).order_by("nome")


# A busca da lista fica na sessão (não em links): Voltar e Salvar retornam a ela (A2).
BUSCA, DESTAQUE = "equipe_busca", "equipe_destaque"
ROTULOS_CAMPO = {"nome": "Nome", "email": "E-mail", "perfil": "Perfil de acesso", "eventos": "Espetáculos autorizados"}
ANCORAS = {"nome": "nome", "email": "email", "perfil": "perfil-campo", "eventos": "eventos-campo"}


def _volta(request):
    busca = request.session.get(BUSCA, "")
    return reverse("configuracoes:equipe") + (f"?{busca}" if busca else "")


def _voltar_com(request, chave):
    request.session[DESTAQUE] = chave
    return redirect(_volta(request))


def _perfis():
    return [(p.value, p.label, equipe.DESCRICOES[p], equipe.TELA_INICIAL[p], equipe.ABRANGENCIA[p], equipe.eh_sistema(p))
            for p in Perfil]


def _contexto_form(request, d, erros, nome_resumo="", **extra):
    resumo_erros = [(ANCORAS[c], f"{ROTULOS_CAMPO[c]}: {t}") for c, t in erros.items() if c in ANCORAS]
    return {"d": d, "erros": erros, "eventos": _eventos(), "escolhidos": [e.pk for e in d.eventos], "perfis": _perfis(),
            "resumo": equipe.resumo(nome_resumo or d.nome, d.perfil, d.eventos), "resumo_erros": resumo_erros,
            "nome_resumo": nome_resumo, "volta": _volta(request), "menu": "equipe", **extra}


@exige("configuracoes")
def lista(request):
    q, perfil, situacao = (request.GET.get(c, "").strip() for c in ("q", "perfil", "situacao"))
    request.session[BUSCA] = urlencode({c: v for c, v in (("q", q), ("perfil", perfil), ("situacao", situacao)) if v})
    linhas = equipe.listar(q, perfil, situacao)
    destaque = request.session.pop(DESTAQUE, "")
    fora = None  # a pessoa alterada que os filtros atuais escondem
    if destaque and not any(li.chave == destaque for li in linhas):
        fora = next((li for li in equipe.listar() if li.chave == destaque), None)
    return render(request, "contas/equipe/lista.html", {
        "linhas": linhas, "q": q, "perfil": perfil, "situacao": situacao, "perfis": Perfil.choices,
        "situacoes": equipe.SITUACOES, "totais": equipe.totais(equipe.listar()), "filtrado": bool(q or perfil or situacao),
        "destaque": destaque, "fora": fora, "menu": "equipe",
    })


@exige("configuracoes")
def novo(request):
    """Novo usuário: nome, e-mail e perfil; Portaria e Bilheteria também os espetáculos (A1)."""
    d, erros = equipe.Leitura(), {}
    if request.method == "POST":
        d = equipe.validar_novo(equipe.ler(request.POST, _eventos()))
        erros = d.erros
        associar = request.POST.get("associar") == "1"
        if d.ok and (d.conta is None or associar):
            membro, nova, erros = equipe.cadastrar(d, request.user, associar=associar)
            if membro:
                texto = f"Usuário cadastrado: {equipe.resumo(membro.usuario.nome, membro.perfil, d.eventos)}."
                if not nova:
                    messages.success(request, texto + " A pessoa entra com o e-mail e a senha que já usa; "
                                     "compras e dados pessoais continuam como estavam.")
                elif equipe.enviar_primeiro_acesso(membro, request.user):
                    messages.success(request, texto + f" Enviamos a {membro.usuario.email} o link para criar a senha.")
                else:
                    messages.warning(request, texto + " O e-mail com o link para criar a senha não saiu. "
                                     "Use Enviar link de primeiro acesso na ficha, ou peça para a pessoa usar "
                                     "Esqueci minha senha na tela de entrada.")
                request.session[BUSCA] = ""  # a pessoa nova aparece na lista inteira
                return _voltar_com(request, f"membro:{membro.pk}")
    return render(request, "contas/equipe/novo.html", _contexto_form(request, d, erros))


@exige("configuracoes")
def convidar(request):
    """Endereço antigo do convite: leva ao cadastro direto."""
    return redirect("configuracoes:equipe_novo")


@exige("configuracoes")
def membro(request, pk):
    m = get_object_or_404(MembroEquipe.objects.select_related("usuario"), pk=pk)
    d = equipe.Leitura(nome=m.usuario.nome, email=m.usuario.email, perfil=m.perfil, eventos=list(equipe.eventos_validos(m)))
    erros = {}
    if request.method == "POST":
        acao = request.POST.get("acao")
        if acao == "suspender":
            erro = equipe.suspender(m, request.user)
            if erro:
                messages.error(request, erro)
            else:
                messages.success(request, f"{m.usuario.nome} suspenso: o acesso foi cortado. O histórico continua.")
            return redirect("configuracoes:equipe_membro", pk=m.pk)
        if acao == "reativar":
            erro = equipe.reativar(m, request.user)
            if erro:
                messages.error(request, erro)
            else:
                messages.success(request, f"{m.usuario.nome} ativo de novo, com o acesso salvo: "
                                 f"{equipe.resumo('', m.perfil, list(equipe.eventos_validos(m)))}.")
            return redirect("configuracoes:equipe_membro", pk=m.pk)
        if acao == "primeiro_acesso":
            if equipe.enviar_primeiro_acesso(m, request.user):
                messages.success(request, f"Link para criar a senha enviado a {m.usuario.email}.")
            else:
                messages.error(request, "O e-mail não saiu. Tente de novo mais tarde ou peça para a pessoa usar "
                               "Esqueci minha senha na tela de entrada.")
            return redirect("configuracoes:equipe_membro", pk=m.pk)
        nova = equipe.ler(request.POST, _eventos(), com_contato=False)
        nova.nome, nova.email = d.nome, d.email
        perfil_antes, vinculos_antes = m.perfil, list(m.eventos_permitidos.all())
        erros = nova.erros or equipe.alterar(m, nova, request.user)
        if not erros:
            mudanca = equipe.mudanca_de_abrangencia(perfil_antes, vinculos_antes, nova.perfil)
            messages.success(request, f"Alterações de {m.usuario.nome} salvas: {equipe.resumo('', nova.perfil, nova.eventos)}."
                             + (f" {mudanca}." if mudanca else "") + " Vale no próximo clique.")
            return _voltar_com(request, f"membro:{m.pk}")
        d = nova
    m.refresh_from_db()
    salvos = list(m.eventos_permitidos.order_by("nome"))
    validos = list(equipe.eventos_validos(m))
    return render(request, "contas/equipe/membro.html", _contexto_form(
        request, d, erros, nome_resumo=m.usuario.nome, membro=m, ultimo_admin=equipe._ultimo_admin(m),
        eu=m.usuario_id == request.user.pk, indisponiveis=[e for e in salvos if e not in validos],
        resumo_salvo=equipe.resumo("", m.perfil, validos), vinculos_salvos=len(salvos),
        sem_vinculo=not equipe.eh_sistema(m.perfil) and not validos, nunca_entrou=m.usuario.last_login is None))


@exige("configuracoes")
@require_POST
def convite_acao(request, pk):
    """Reenviar e cancelar convite deixaram de existir: o acesso é cadastrado direto."""
    messages.info(request, "Os convites foram substituídos pelo cadastro direto. Use Novo usuário.")
    return redirect("configuracoes:equipe")


def aceitar_convite(request, token):
    """Link de convite anterior ao cadastro direto: não concede acesso (A1)."""
    return render(request, "contas/equipe/aceitar.html", {
        "erro": "Este link de convite não vale mais. O acesso à equipe agora é cadastrado pelo administrador. "
                "Se você já foi cadastrado, entre com o seu e-mail e senha ou use Esqueci minha senha."}, status=410)


class PrimeiroAcesso(auth.PasswordResetConfirmView):
    """Link do e-mail de cadastro: a pessoa cria a senha (mecanismo de redefinição, prazo de 7 dias)."""

    token_generator = primeiro_acesso
    success_url = reverse_lazy("password_reset_complete")
    extra_context = {"primeiro_acesso": True}

    def form_valid(self, form):
        resposta = super().form_valid(form)
        # O link chegou no e-mail: ele está confirmado.
        Usuario.objects.filter(pk=form.user.pk, email_confirmado_em__isnull=True).update(email_confirmado_em=timezone.now())
        return resposta
