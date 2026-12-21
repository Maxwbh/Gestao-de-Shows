"""Configurações › Equipe (S06, HU-004) e o aceite do convite. Só o Administrador gere a equipe (HU-005)."""
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import login, password_validation
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from eventos.models import Evento

from . import equipe
from .models import ConviteEquipe, MembroEquipe, Perfil, Usuario
from .permissoes import INICIO, exige


def _eventos():
    return Evento.objects.exclude(status=Evento.Status.CANCELADO).order_by("nome")


# A busca da lista fica na sessão (não em links): Voltar e Salvar retornam a ela (A2).
BUSCA, DESTAQUE = "equipe_busca", "equipe_destaque"
ROTULOS_CAMPO = {"nome": "Nome", "email": "E-mail", "perfil": "Perfil", "eventos": "Eventos permitidos"}
ANCORAS = {"nome": "nome", "email": "email", "perfil": "perfil-campo", "eventos": "eventos-campo"}


def _volta(request):
    busca = request.session.get(BUSCA, "")
    return reverse("configuracoes:equipe") + (f"?{busca}" if busca else "")


def _voltar_com(request, chave):
    request.session[DESTAQUE] = chave
    return redirect(_volta(request))


def _contexto_form(request, d, erros, nome_resumo="", **extra):
    resumo_erros = [(ANCORAS[c], f"{ROTULOS_CAMPO[c]}: {t}") for c, t in erros.items() if c in ANCORAS]
    return {"d": d, "erros": erros, "eventos": _eventos(), "escolhidos": [e.pk for e in d.eventos],
            "perfis": [(p.value, p.label, equipe.DESCRICOES[p], equipe.TELA_INICIAL[p]) for p in Perfil],
            "resumo": equipe.resumo(nome_resumo or d.nome, d.perfil, d.eventos, d.todos), "resumo_erros": resumo_erros,
            "nome_resumo": nome_resumo,
            "volta": _volta(request), "menu": "equipe", **extra}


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
def convidar(request):
    d, erros = equipe.Leitura(), {}
    if request.method == "POST":
        d = equipe.validar_convite(equipe.ler(request.POST, _eventos()))
        erros = d.erros
        if d.ok:
            convite, erros = equipe.convidar(d, request.user)
            if convite:
                messages.success(request, f"Convite enviado para {convite.email}. O link vale por 7 dias.")
                request.session[BUSCA] = ""  # o convite novo aparece na lista inteira
                return _voltar_com(request, f"convite:{convite.pk}")
    return render(request, "contas/equipe/convidar.html", _contexto_form(request, d, erros))


@exige("configuracoes")
def membro(request, pk):
    m = get_object_or_404(MembroEquipe.objects.select_related("usuario"), pk=pk)
    d = equipe.Leitura(nome=m.usuario.nome, email=m.usuario.email, perfil=m.perfil, eventos=list(m.eventos_permitidos.all()))
    d.todos = not d.eventos and d.perfil != Perfil.PORTARIA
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
            equipe.reativar(m, request.user)
            salvos = list(m.eventos_permitidos.all())
            messages.success(request, f"{m.usuario.nome} ativo de novo, com o acesso salvo: "
                             f"{equipe.resumo('', m.perfil, salvos, not salvos)}.")
            return redirect("configuracoes:equipe_membro", pk=m.pk)
        nova = equipe.ler(request.POST, _eventos(), com_contato=False)
        nova.nome, nova.email = d.nome, d.email
        erros = nova.erros or equipe.alterar(m, nova, request.user)
        if not erros:
            messages.success(request, f"Acesso de {m.usuario.nome} salvo: {equipe.resumo('', nova.perfil, nova.eventos, nova.todos)}."
                             " Vale no próximo clique.")
            return _voltar_com(request, f"membro:{m.pk}")
        d = nova
    m.refresh_from_db()
    salvos = list(m.eventos_permitidos.all())
    ids_disponiveis = set(_eventos().values_list("pk", flat=True))
    return render(request, "contas/equipe/membro.html", _contexto_form(
        request, d, erros, nome_resumo=m.usuario.nome, membro=m, ultimo_admin=equipe._ultimo_admin(m),
        eu=m.usuario_id == request.user.pk, indisponiveis=[e for e in salvos if e.pk not in ids_disponiveis],
        resumo_salvo=equipe.resumo("", m.perfil, salvos, not salvos),  # vazio salvo = todos (permissoes.eventos_visiveis)
        portaria_sem_evento=m.perfil == Perfil.PORTARIA and not salvos))


@exige("configuracoes")
@require_POST
def convite_acao(request, pk):
    c = get_object_or_404(ConviteEquipe, pk=pk)
    if request.POST.get("acao") == "reenviar" and equipe.reenviar(c, request.user):
        messages.success(request, f"Convite reenviado para {c.email}, com novo link válido por 7 dias.")
    elif request.POST.get("acao") == "cancelar" and equipe.cancelar(c, request.user):
        messages.success(request, f"Convite de {c.email} cancelado. O link deixou de valer.")
    return _voltar_com(request, f"convite:{c.pk}")


def _destino(membro):
    return INICIO[Perfil(membro.perfil)]


def aceitar_convite(request, token):
    """Link do e-mail: cria a conta (ou usa a existente) e entra na equipe."""
    convite, erro = equipe.convite_do_token(token)
    if erro:
        return render(request, "contas/equipe/aceitar.html", {"erro": erro}, status=400)
    existente = Usuario.objects.filter(email__iexact=convite.email).first()
    erros, nome = {}, convite.nome
    usuario = request.user if request.user.is_authenticated else None
    outra_conta = usuario is not None and usuario.email.lower() != convite.email.lower()
    if request.method == "POST" and not outra_conta:
        if usuario is None and existente is None:
            nome = (request.POST.get("nome") or "").strip()
            senha, senha2 = request.POST.get("senha") or "", request.POST.get("senha2") or ""
            if not nome:
                erros["nome"] = "Informe o seu nome"
            if senha != senha2:
                erros["senha2"] = "As senhas não conferem"
            try:
                password_validation.validate_password(senha, Usuario(email=convite.email, nome=nome))
            except ValidationError as e:
                erros["senha"] = " ".join(e.messages)
            if not erros:
                with transaction.atomic():
                    usuario = Usuario.objects.create_user(convite.email, senha, nome=nome)
                    novo = equipe.aceitar(convite, usuario)
                if novo is None:
                    return render(request, "contas/equipe/aceitar.html", {"erro": "Este convite não vale mais."}, status=400)
                login(request, usuario, backend="django.contrib.auth.backends.ModelBackend")
                messages.success(request, f"Bem-vindo à equipe, {nome}. Seu perfil é {Perfil(novo.perfil).label}.")
                return redirect(_destino(novo))
        elif usuario is not None:
            if MembroEquipe.objects.filter(usuario=usuario).exists():
                return render(request, "contas/equipe/aceitar.html",
                              {"erro": "Sua conta já faz parte da equipe. Fale com o administrador da equipe."}, status=400)
            novo = equipe.aceitar(convite, usuario)
            if novo is None:
                return render(request, "contas/equipe/aceitar.html", {"erro": "Este convite não vale mais."}, status=400)
            messages.success(request, f"Convite aceito. Seu perfil é {Perfil(novo.perfil).label}.")
            return redirect(_destino(novo))
    return render(request, "contas/equipe/aceitar.html", {
        "convite": convite, "perfil": Perfil(convite.perfil).label, "descricao": equipe.DESCRICOES[convite.perfil],
        "eventos": equipe._eventos_txt(convite.eventos_permitidos.all()), "existente": existente, "usuario": usuario,
        "outra_conta": outra_conta, "erros": erros, "nome": nome, "caminho": request.path,
    })
