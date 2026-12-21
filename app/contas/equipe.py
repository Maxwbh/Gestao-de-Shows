"""Equipe: convite e usuários (HU-004) com os perfis da HU-005.

Convite por e-mail com link de uso único (o banco guarda só o hash do token),
válido por 7 dias; pode ser reenviado (novo link e novo prazo) ou cancelado.
Situações na lista: Convidado, Expirado, Ativo e Suspenso. Suspender corta o
acesso no próximo clique e não apaga o histórico; ninguém da equipe é excluído.
Sempre fica pelo menos um Administrador ativo. Tudo vai para a auditoria.
"""
import hashlib
import secrets
from dataclasses import dataclass, field
from datetime import timedelta

from django.conf import settings
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from comum import datas
from privacidade.models import RegistroAuditoria

from .models import ConviteEquipe, MembroEquipe, Perfil, Usuario

VALIDADE = timedelta(days=7)
FUSO = "America/Sao_Paulo"

# Resumo para a escolha do perfil (A1). A regra de verdade é contas.permissoes.ACOES.
DESCRICOES = {
    Perfil.ADMINISTRADOR: "Configura a produtora, a equipe e os recebimentos. Acessa todas as áreas",
    Perfil.PRODUTOR: "Organiza eventos, ingressos, kits e cupons. Também pode operar a entrada e a bilheteria",
    Perfil.FINANCEIRO: "Confere pedidos, recebimentos e reembolsos",
    Perfil.PORTARIA: "Valida ingressos e registra entradas",
    Perfil.BILHETERIA: "Registra vendas presenciais",
}
TELA_INICIAL = {
    Perfil.ADMINISTRADOR: "Meus eventos", Perfil.PRODUTOR: "Meus eventos", Perfil.FINANCEIRO: "Recebimentos",
    Perfil.PORTARIA: "Check-in", Perfil.BILHETERIA: "Bilheteria",
}
SEM_EVENTO = "Escolha pelo menos um evento ou marque Todos os eventos."
SEM_EVENTO_PORTARIA = "Escolha pelo menos um evento. A Portaria só valida ingressos dos eventos marcados."
SITUACOES = [("", "Todas"), ("convidado", "Convidado"), ("expirado", "Convite expirado"), ("ativo", "Ativo"),
             ("suspenso", "Suspenso")]
ROTULOS = dict(SITUACOES)


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def auditar(usuario, acao, objeto_tipo, objeto_id, depois=None, antes=None, motivo=""):
    RegistroAuditoria.objects.create(usuario=usuario, acao=acao, objeto_tipo=objeto_tipo, objeto_id=str(objeto_id),
                                     antes=antes, depois=depois, motivo=motivo)


def _eventos_txt(eventos):
    nomes = [e.nome for e in eventos]
    return ", ".join(nomes) if nomes else "Todos os eventos"


def resumo(nome, perfil, eventos, todos):
    """Quem · perfil · abrangência, como a tela mostra antes de confirmar (A1)."""
    rotulo = Perfil(perfil).label if perfil in Perfil.values else "Escolha um perfil"
    if todos:
        alcance = "Todos os eventos"
    elif not eventos:
        alcance = "Escolha os eventos"
    elif len(eventos) > 3:
        alcance = f"{len(eventos)} eventos"
    else:
        alcance = ", ".join(e.nome for e in eventos)
    return " · ".join(p for p in (nome, rotulo, alcance) if p)


# --- Lista ---

@dataclass
class Linha:
    tipo: str  # "membro" ou "convite"
    obj: object
    nome: str
    email: str
    perfil: str
    situacao: str
    eventos: str
    ultimo_acesso: str = ""
    detalhe: str = ""

    @property
    def rotulo(self):
        return ROTULOS[self.situacao]

    @property
    def chave(self):
        return f"{self.tipo}:{self.obj.pk}"


def situacao_convite(convite, agora=None):
    agora = agora or timezone.now()
    if convite.situacao == ConviteEquipe.Situacao.PENDENTE and convite.expira_em <= agora:
        return "expirado"
    return "convidado"


def listar(q="", perfil="", situacao="", agora=None):
    agora = agora or timezone.now()
    linhas = []
    convites = ConviteEquipe.objects.filter(situacao=ConviteEquipe.Situacao.PENDENTE).prefetch_related("eventos_permitidos")
    for c in convites.order_by("-criado_em"):
        s = situacao_convite(c, agora)
        detalhe = (f"Convite expirou em {datas.exibir(c.expira_em, FUSO)}" if s == "expirado"
                   else f"Convite vale até {datas.exibir(c.expira_em, FUSO)}")
        linhas.append(Linha("convite", c, c.nome, c.email, c.perfil, s, _eventos_txt(c.eventos_permitidos.all()),
                            detalhe=detalhe))
    for m in MembroEquipe.objects.select_related("usuario").prefetch_related("eventos_permitidos").order_by("usuario__nome"):
        acesso = datas.exibir(m.ultimo_acesso_em, FUSO) if m.ultimo_acesso_em else "Nunca entrou"
        linhas.append(Linha("membro", m, m.usuario.nome, m.usuario.email, m.perfil, m.situacao,
                            _eventos_txt(m.eventos_permitidos.all()), ultimo_acesso=acesso,
                            detalhe=f"Suspenso em {datas.exibir(m.suspenso_em, FUSO)}" if m.suspenso_em and
                            m.situacao == MembroEquipe.Situacao.SUSPENSO else ""))
    termo = q.strip().lower()
    return [li for li in linhas
            if (not termo or termo in li.nome.lower() or termo in li.email.lower())
            and (not perfil or li.perfil == perfil) and (not situacao or li.situacao == situacao)]


def totais(linhas):
    return {s: sum(1 for li in linhas if li.situacao == s) for s in ("ativo", "convidado", "expirado", "suspenso")}


# --- Formulário (convite e edição) ---

@dataclass
class Leitura:
    erros: dict = field(default_factory=dict)
    nome: str = ""
    email: str = ""
    perfil: str = ""
    eventos: list = field(default_factory=list)
    todos: bool = False
    existente: tuple = ()  # (url, rótulo) da pessoa ou do convite com o mesmo e-mail

    @property
    def ok(self):
        return not self.erros


def ler(post, eventos_qs, com_contato=True):
    d = Leitura(nome=(post.get("nome") or "").strip(), email=(post.get("email") or "").strip().lower(),
                perfil=post.get("perfil") or "")
    if com_contato:
        if not d.nome:
            d.erros["nome"] = "Informe o nome"
        try:
            validate_email(d.email)
        except Exception:  # noqa: BLE001
            d.erros["email"] = "Informe um e-mail válido, ex.: nome@escola.com.br"
    if d.perfil not in Perfil.values:
        d.erros["perfil"] = "Escolha o perfil"
    ids = [int(x) for x in post.getlist("eventos") if x.isdecimal()]
    d.eventos = list(eventos_qs.filter(pk__in=ids).order_by("nome"))
    d.todos = post.get("todos") == "1"
    if d.perfil == Perfil.PORTARIA and (d.todos or not d.eventos):
        d.todos = False
        d.erros["eventos"] = SEM_EVENTO_PORTARIA
    elif d.todos and ids:
        d.erros["eventos"] = "Escolha todos os eventos ou marque eventos específicos."
    elif len(set(ids)) != len(d.eventos):
        d.erros["eventos"] = "Um evento ficou indisponível. Confira a seleção."
    elif "escolher_eventos" in post and not d.todos and not d.eventos:
        d.erros["eventos"] = SEM_EVENTO
    return d


def validar_convite(d):
    if "email" in d.erros:
        return d
    membro = MembroEquipe.objects.filter(usuario__email__iexact=d.email).first()
    convite = ConviteEquipe.objects.filter(email__iexact=d.email, situacao=ConviteEquipe.Situacao.PENDENTE).first()
    if membro:
        ativo = membro.situacao == MembroEquipe.Situacao.ATIVO
        d.erros["email"] = "Esta pessoa já faz parte da equipe" if ativo else "Esta pessoa está com o acesso suspenso"
        d.existente = (reverse("configuracoes:equipe_membro", args=[membro.pk]),
                       "Editar acesso" if ativo else "Revisar e reativar")
    elif convite and convite.expira_em > timezone.now():
        d.erros["email"] = "Já existe um convite pendente para este e-mail"
        d.existente = (f"{reverse('configuracoes:equipe')}?situacao=convidado", "Ver o convite e reenviar")
    return d


def _link(token):
    return f"{settings.SITE_URL}{reverse('aceitar_convite', args=[token])}"


MODELO_CONVITE = {
    "nome": "Convite da equipe", "assunto": "Convite para a equipe — Gestão de Shows",
    "corpo": ("Olá, {nome}.\n\n{quem} convidou você para a equipe no Gestão de Shows, com o perfil {perfil}.\n"
              "Eventos: {eventos}.\n\nPara aceitar, abra o link:\n{link}\n\n"
              "O link vale até {validade}. Se você não esperava este convite, ignore esta mensagem."),
}


def _enviar(convite, token):
    """E-mail do convite pelo modelo editável (HU-173). O link carrega o token: o log guarda só o assunto."""
    from uuid import uuid4

    from comunicacao.models import ModeloEmail
    from kits.servicos import _enviar as enviar_modelo
    from kits.servicos import _modelo

    modelo = _modelo(ModeloEmail.Codigo.CONVITE_EQUIPE, MODELO_CONVITE)
    valores = {"nome": convite.nome, "quem": convite.convidado_por.nome,
               "perfil": f"{Perfil(convite.perfil).label} ({DESCRICOES[convite.perfil].lower()})",
               "eventos": _eventos_txt(convite.eventos_permitidos.all()), "link": _link(token),
               "validade": datas.exibir(convite.expira_em, FUSO)}
    enviar_modelo(modelo, f"convite:{convite.pk}:{uuid4().hex}", convite.email, valores, None)  # falha fica no log


@transaction.atomic
def convidar(d, quem, agora=None):
    """Cria o convite e envia o e-mail. Devolve (convite, erros)."""
    agora = agora or timezone.now()
    # Convite pendente já vencido não bloqueia um novo.
    ConviteEquipe.objects.filter(email__iexact=d.email, situacao=ConviteEquipe.Situacao.PENDENTE,
                                 expira_em__lte=agora).update(situacao=ConviteEquipe.Situacao.EXPIRADO)
    token = secrets.token_urlsafe(32)
    try:
        with transaction.atomic():
            convite = ConviteEquipe.objects.create(nome=d.nome, email=d.email, perfil=d.perfil, token_hash=_hash(token),
                                                   expira_em=agora + VALIDADE, convidado_por=quem)
    except IntegrityError:
        return None, {"email": "Já existe um convite para este e-mail: use Reenviar na lista"}
    convite.eventos_permitidos.set(d.eventos)
    auditar(quem, "equipe.convidar", "convite", convite.pk,
            {"email": d.email, "perfil": d.perfil, "eventos": [e.nome for e in d.eventos]})
    transaction.on_commit(lambda: _enviar(convite, token))
    return convite, {}


@transaction.atomic
def reenviar(convite, quem, agora=None):
    """Novo link e novo prazo; o link anterior deixa de valer."""
    agora = agora or timezone.now()
    token = secrets.token_urlsafe(32)
    feitos = ConviteEquipe.objects.filter(pk=convite.pk, situacao=ConviteEquipe.Situacao.PENDENTE).update(
        token_hash=_hash(token), expira_em=agora + VALIDADE, reenviado_em=agora, atualizado_em=agora)
    if not feitos:
        return False
    convite.refresh_from_db()
    auditar(quem, "equipe.reenviar_convite", "convite", convite.pk, {"email": convite.email})
    transaction.on_commit(lambda: _enviar(convite, token))
    return True


def cancelar(convite, quem):
    if not ConviteEquipe.objects.filter(pk=convite.pk, situacao=ConviteEquipe.Situacao.PENDENTE).update(
            situacao=ConviteEquipe.Situacao.CANCELADO, atualizado_em=timezone.now()):
        return False
    auditar(quem, "equipe.cancelar_convite", "convite", convite.pk, {"email": convite.email})
    return True


# --- Aceite ---

def convite_do_token(token, agora=None):
    """(convite, erro). O erro explica por que o link não serve."""
    agora = agora or timezone.now()
    convite = ConviteEquipe.objects.filter(token_hash=_hash(token)).first()
    if convite is None:
        return None, "Este link de convite não vale mais. Peça ao administrador da equipe um novo convite."
    if convite.situacao == ConviteEquipe.Situacao.ACEITO:
        return None, "Este convite já foi aceito. Entre com o seu e-mail e senha."
    if convite.situacao != ConviteEquipe.Situacao.PENDENTE:
        return None, "Este convite foi cancelado. Peça ao administrador da equipe um novo convite."
    if convite.expira_em <= agora:
        return None, (f"Este convite expirou em {datas.exibir(convite.expira_em, FUSO)}. "
                      "Peça ao administrador da equipe para reenviá-lo.")
    return convite, ""


@transaction.atomic
def aceitar(convite, usuario, agora=None):
    """Vincula o usuário à equipe com o perfil e os eventos do convite."""
    agora = agora or timezone.now()
    if not ConviteEquipe.objects.filter(pk=convite.pk, situacao=ConviteEquipe.Situacao.PENDENTE, expira_em__gt=agora).update(
            situacao=ConviteEquipe.Situacao.ACEITO, aceito_por=usuario, atualizado_em=agora):
        return None
    if MembroEquipe.objects.filter(usuario=usuario).exists():
        raise ValueError("Usuário já é da equipe")
    membro = MembroEquipe.objects.create(usuario=usuario, perfil=convite.perfil)
    membro.eventos_permitidos.set(convite.eventos_permitidos.all())
    if usuario.email_confirmado_em is None:  # o link chegou no e-mail: ele está confirmado
        Usuario.objects.filter(pk=usuario.pk).update(email_confirmado_em=agora)
    auditar(usuario, "equipe.aceitar_convite", "membro", membro.pk, {"perfil": membro.perfil, "convite": convite.pk})
    return membro


# --- Membros ---

def admins_ativos(excluir=None):
    qs = MembroEquipe.objects.filter(perfil=Perfil.ADMINISTRADOR, situacao=MembroEquipe.Situacao.ATIVO,
                                     usuario__is_active=True)
    return qs.exclude(pk=getattr(excluir, "pk", None))


def _ultimo_admin(membro):
    return (membro.perfil == Perfil.ADMINISTRADOR and membro.situacao == MembroEquipe.Situacao.ATIVO
            and not admins_ativos(excluir=membro).exists())


ULTIMO_ADMIN = "É o único Administrador ativo. Convide ou promova outra pessoa a Administrador antes."


@transaction.atomic
def alterar(membro, d, quem):
    """Perfil e eventos. Vale no próximo clique (o perfil é lido a cada pedido)."""
    if d.perfil != membro.perfil and _ultimo_admin(membro):
        return {"perfil": ULTIMO_ADMIN}
    antes = {"perfil": membro.perfil, "eventos": [e.nome for e in membro.eventos_permitidos.all()]}
    membro.perfil = d.perfil
    membro.save(update_fields=["perfil", "atualizado_em"])
    membro.eventos_permitidos.set(d.eventos)
    depois = {"perfil": membro.perfil, "eventos": [e.nome for e in d.eventos]}
    if depois != antes:
        auditar(quem, "equipe.alterar", "membro", membro.pk, depois | {"email": membro.usuario.email}, antes)
    return {}


@transaction.atomic
def suspender(membro, quem, agora=None):
    """Corta o acesso no próximo clique, sem apagar nada. Devolve o erro, se houver."""
    agora = agora or timezone.now()
    membro = MembroEquipe.objects.select_for_update().get(pk=membro.pk)
    if membro.situacao != MembroEquipe.Situacao.ATIVO:
        return ""
    if _ultimo_admin(membro):
        return ULTIMO_ADMIN
    membro.situacao, membro.suspenso_em = MembroEquipe.Situacao.SUSPENSO, agora
    membro.save(update_fields=["situacao", "suspenso_em", "atualizado_em"])
    auditar(quem, "equipe.suspender", "membro", membro.pk, {"email": membro.usuario.email})
    return ""


def reativar(membro, quem):
    if MembroEquipe.objects.filter(pk=membro.pk, situacao=MembroEquipe.Situacao.SUSPENSO).update(
            situacao=MembroEquipe.Situacao.ATIVO, suspenso_em=None, atualizado_em=timezone.now()):
        auditar(quem, "equipe.reativar", "membro", membro.pk, {"email": membro.usuario.email})


def registrar_acesso(usuario, agora=None):
    MembroEquipe.objects.filter(usuario=usuario).update(ultimo_acesso_em=agora or timezone.now())
