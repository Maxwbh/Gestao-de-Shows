"""Configurações › Usuários (S06, HU-004): cadastro direto, edição e suspensão. Só o Administrador (HU-005).

Os endereços do convite antigo continuam existindo só para explicar que não valem mais."""
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import views as auth
from django.contrib.auth.forms import PasswordResetForm
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST

from eventos.models import Evento

from . import equipe
from .models import MembroEquipe, Perfil, Usuario
from .permissoes import OPERACIONAIS, exige
from .tokens import primeiro_acesso


def _eventos():
    return Evento.objects.exclude(status=Evento.Status.CANCELADO).order_by("nome")


# A busca da lista fica na sessão (não em links): Voltar e Salvar retornam a ela (A2).
BUSCA, DESTAQUE = "equipe_busca", "equipe_destaque"
ROTULOS_CAMPO = {"nome": "Nome", "email": "E-mail", "telefone": "Telefone", "perfis": "Perfis de acesso",
                 "acessos": "Permissões por espetáculo"}
ANCORAS = {"nome": "nome", "email": "email", "telefone": "telefone", "perfis": "perfis", "acessos": "acessos"}
ACOES_HISTORICO = {
    "equipe.cadastrar": "Cadastro", "equipe.alterar": "Perfis e permissões alterados",
    "equipe.liberar_espetaculo": "Espetáculo liberado", "equipe.suspender": "Desativado", "equipe.reativar": "Reativado",
    "equipe.enviar_primeiro_acesso": "Link para criar a senha", "equipe.redefinir_senha": "Link para redefinir a senha",
    "equipe.revisar_abrangencia": "Revisão das permissões",
}


def _volta(request):
    busca = request.session.get(BUSCA, "")
    return reverse("configuracoes:equipe") + (f"?{busca}" if busca else "")


def _voltar_com(request, chave):
    request.session[DESTAQUE] = chave
    return redirect(_volta(request))


def _perfis():
    return [(p.value, p.label, equipe.DESCRICOES[p], equipe.eh_sistema(p)) for p in Perfil]


def _contexto_form(request, d, erros, nome_resumo="", **extra):
    resumo_erros = [(ANCORAS[c], f"{ROTULOS_CAMPO[c]}: {t}") for c, t in erros.items() if c in ANCORAS]
    na_tabela = {e.pk for e in d.linhas}
    return {"d": d, "erros": erros, "eventos": _eventos(), "fora_da_tabela": [e for e in _eventos() if e.pk not in na_tabela],
            "perfis": _perfis(), "perfis_escolhidos": [p.value for p in d.perfis],
            "perfis_sistema_escolhidos": any(equipe.eh_sistema(p) for p in d.perfis),
            "linhas": [(e, d.marcado(e, Perfil.PORTARIA), d.marcado(e, Perfil.BILHETERIA)) for e in d.linhas],
            "resumo": equipe.resumo(nome_resumo or d.nome, d.perfis, d.acessos), "resumo_erros": resumo_erros,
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
    """Novo usuário: dados pessoais, um ou mais perfis e, para Portaria e Bilheteria, os espetáculos."""
    d, erros = equipe.Leitura(), {}
    if request.method == "POST":
        d = equipe.ler(request.POST, _eventos())
        if d.adicionou:
            return render(request, "contas/equipe/novo.html", _contexto_form(request, d, {}, foco="acessos"))
        d = equipe.validar_novo(d)
        erros = d.erros
        associar = request.POST.get("associar") == "1"
        if d.ok and (d.conta is None or associar):
            membro, nova, erros = equipe.cadastrar(d, request.user, associar=associar)
            if membro:
                texto = f"Usuário cadastrado: {equipe.resumo(membro.usuario.nome, d.perfis, d.acessos)}."
                if not d.ativo:
                    messages.success(request, texto + " Ficou inativo: ative na ficha quando a pessoa for começar.")
                elif not nova:
                    messages.success(request, texto + " A pessoa entra com o e-mail e a senha que já usa; "
                                     "compras e dados pessoais continuam como estavam.")
                elif equipe.enviar_primeiro_acesso(membro, request.user):
                    messages.success(request, texto + f" Enviamos a {membro.usuario.email} o link para criar a senha.")
                else:
                    messages.warning(request, texto + " O e-mail com o link para criar a senha não saiu. "
                                     "Use Redefinir senha no menu da lista, ou peça para a pessoa usar "
                                     "Esqueci minha senha na tela de entrada.")
                request.session[BUSCA] = ""  # a pessoa nova aparece na lista inteira
                return _voltar_com(request, f"membro:{membro.pk}")
    return render(request, "contas/equipe/novo.html", _contexto_form(request, d, erros))


@exige("configuracoes")
def convidar(request):
    """Endereço antigo do convite: leva ao cadastro direto."""
    return redirect("configuracoes:equipe_novo")


def _leitura_salva(m):
    acessos = equipe.acessos_validos(m)
    linhas = equipe.eventos_validos(m)
    return equipe.Leitura(nome=m.usuario.nome, email=m.usuario.email, telefone=m.telefone,
                          ativo=m.situacao == MembroEquipe.Situacao.ATIVO, perfis=equipe.ordenar(m.perfis),
                          acessos=acessos, linhas=linhas)


def _redefinir_senha(request, m):
    """Link para criar ou trocar a senha. Quem nunca entrou recebe o de primeiro acesso (7 dias)."""
    if m.usuario.last_login is None:
        return equipe.enviar_primeiro_acesso(m, request.user)
    form = PasswordResetForm({"email": m.usuario.email})
    ok = form.is_valid()
    if ok:
        try:
            form.save(request=request, use_https=request.is_secure())
        except Exception:  # noqa: BLE001 - o e-mail falhou; o Administrador vê o aviso
            ok = False
    equipe.auditar(request.user, "equipe.redefinir_senha", "membro", m.pk, {"email": m.usuario.email, "enviado": ok})
    return ok


def _acao_rapida(request, m, acao):
    """Ações do menu da lista e da ficha. Devolve a resposta, ou None para seguir com o formulário."""
    if acao == "suspender":
        erro = equipe.suspender(m, request.user)
        if erro:
            messages.error(request, erro)
        else:
            messages.success(request, f"{m.usuario.nome} desativado: o acesso foi cortado. O histórico continua.")
    elif acao == "reativar":
        erro = equipe.reativar(m, request.user)
        if erro:
            messages.error(request, erro)
        else:
            m.refresh_from_db()
            messages.success(request, f"{m.usuario.nome} ativo de novo, com o acesso salvo: "
                             f"{equipe.resumo('', m.perfis, equipe.acessos_validos(m))}.")
    elif acao in ("primeiro_acesso", "redefinir_senha"):
        if _redefinir_senha(request, m):
            messages.success(request, f"Link para criar a senha enviado a {m.usuario.email}.")
        else:
            messages.error(request, "O e-mail não saiu. Tente de novo mais tarde ou peça para a pessoa usar "
                           "Esqueci minha senha na tela de entrada.")
    else:
        return None
    if request.POST.get("origem") == "lista":
        return _voltar_com(request, f"membro:{m.pk}")
    return redirect("configuracoes:equipe_membro", pk=m.pk)


@exige("configuracoes")
def membro(request, pk):
    m = get_object_or_404(MembroEquipe.objects.select_related("usuario"), pk=pk)
    d, erros = _leitura_salva(m), {}
    if request.method == "POST":
        resposta = _acao_rapida(request, m, request.POST.get("acao"))
        if resposta:
            return resposta
        nova = equipe.ler(request.POST, _eventos(), com_contato=False)
        nova.nome, nova.email = d.nome, d.email
        if nova.adicionou:
            return render(request, "contas/equipe/membro.html", _contexto_ficha(request, m, nova, {}, foco="acessos"))
        erros = dict(nova.erros)
        if not erros:
            perfis_antes = list(m.perfis)
            erros, _, revogadas = equipe.alterar(m, nova, request.user)
            if not erros:
                erro_situacao = ""
                if nova.ativo and m.situacao == MembroEquipe.Situacao.SUSPENSO:
                    erro_situacao = equipe.reativar(m, request.user)
                elif not nova.ativo and m.situacao == MembroEquipe.Situacao.ATIVO:
                    erro_situacao = equipe.suspender(m, request.user)
                mudanca = equipe.mudanca_de_perfis(perfis_antes, nova.perfis, revogadas)
                messages.success(request, f"Alterações de {m.usuario.nome} salvas: "
                                 f"{equipe.resumo('', nova.perfis, nova.acessos)}." + (f" {mudanca}." if mudanca else "")
                                 + " Vale no próximo clique.")
                if erro_situacao:
                    messages.error(request, erro_situacao)
                return _voltar_com(request, f"membro:{m.pk}")
        d = nova
    return render(request, "contas/equipe/membro.html", _contexto_ficha(request, m, d, erros))


def _contexto_ficha(request, m, d, erros, **extra):
    m.refresh_from_db()
    salvos = equipe.acessos_validos(m)
    cancelados = [a.evento for a in m.acessos.select_related("evento").filter(evento__status=Evento.Status.CANCELADO)]
    historico = [(r, ACOES_HISTORICO.get(r.acao, r.acao)) for r in equipe.historico(m)]
    return _contexto_form(
        request, d, erros, nome_resumo=m.usuario.nome, membro=m, ultimo_admin=equipe._ultimo_admin(m),
        eu=m.usuario_id == request.user.pk, indisponiveis=cancelados, historico=historico,
        resumo_salvo=equipe.resumo("", m.perfis, salvos), sem_vinculo=[p.label for p, e in salvos.items() if not e],
        nunca_entrou=m.usuario.last_login is None, **extra)


@exige("configuracoes")
def liberar(request, pk):
    """Liberar espetáculo: janela compacta, sem abrir o cadastro completo."""
    m = get_object_or_404(MembroEquipe.objects.select_related("usuario"), pk=pk)
    perfis = [p for p in equipe.ordenar(m.perfis) if p in OPERACIONAIS]
    erro, marcados = "", [p.value for p in perfis] if len(perfis) == 1 else []
    if request.method == "POST":
        evento = _eventos().filter(pk=request.POST.get("evento") or 0).first() if (request.POST.get("evento") or "").isdecimal() else None
        # Uma ou as duas funções (decisão de 28/12/2026); a escolha volta marcada se houver erro (UX-002).
        marcados = [p for p in request.POST.getlist("perfil") if p] or ([perfis[0].value] if len(perfis) == 1 else [])
        if evento is None:
            erro = "Escolha o espetáculo"
        elif not marcados:
            erro = "Escolha a função neste espetáculo"
        else:
            erro, feitos = equipe.liberar_varios(m, evento, marcados, request.user)
        if not erro:
            funcoes = " e ".join(Perfil(p).label for p in feitos)
            messages.success(request, f"{evento.nome} liberado para {m.usuario.nome} na {funcoes}.")
            return _voltar_com(request, f"membro:{m.pk}")
    modelo = "contas/equipe/_liberar.html" if request.headers.get("HX-Request") else "contas/equipe/liberar.html"
    return render(request, modelo, {"membro": m, "perfis": perfis, "eventos": _eventos(), "erro": erro, "marcados": marcados,
                                    "escolhido": request.POST.get("evento", ""), "volta": _volta(request), "menu": "equipe"},
                  status=422 if erro else 200)


@exige("configuracoes")
def desativar(request, pk):
    """Confirmar antes de desativar (UX-004): nome, funções e o que acontece. Cancelar não muda nada."""
    m = get_object_or_404(MembroEquipe.objects.select_related("usuario"), pk=pk)
    if request.method == "POST":
        return _acao_rapida(request, m, "suspender")
    modelo = "contas/equipe/_desativar.html" if request.headers.get("HX-Request") else "contas/equipe/desativar.html"
    return render(request, modelo, {"membro": m, "funcoes": equipe.resumo("", m.perfis, equipe.acessos_validos(m)),
                                    "volta": _volta(request), "menu": "equipe"})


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
