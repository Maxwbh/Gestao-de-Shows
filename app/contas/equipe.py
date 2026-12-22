"""Usuários da equipe (HU-004) com os perfis da HU-005: cadastro direto pelo Administrador.

O Administrador cadastra nome, e-mail e perfil; o cadastro vale na hora, sem convite
nem aceite. Administrador, Produtor e Financeiro têm abrangência de sistema: atuam em
todos os espetáculos, cada um nas funções do seu perfil. Portaria e Bilheteria só
atuam nos espetáculos vinculados; sem vínculo válido ficam sem acesso. Quem é novo
recebe um link para criar a senha (o mecanismo de redefinição de senha); quem já tem
conta de comprador continua com a senha, as compras e os dados. Suspender corta o
acesso no próximo clique e não apaga o histórico; ninguém da equipe é excluído.
Sempre fica pelo menos um Administrador ativo. Tudo vai para a auditoria.
"""
import secrets
from dataclasses import dataclass, field

from django.conf import settings
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from comum import datas
from privacidade.models import RegistroAuditoria

from .models import ConviteEquipe, MembroEquipe, Perfil, Usuario
from .permissoes import OPERACIONAIS, SISTEMA
from .tokens import VALIDADE_PRIMEIRO_ACESSO, primeiro_acesso

FUSO = "America/Sao_Paulo"

# Resumo para a escolha do perfil (A1). A regra de verdade é contas.permissoes.ACOES.
DESCRICOES = {
    Perfil.ADMINISTRADOR: "Configura o sistema e gerencia usuários e recebimentos",
    Perfil.PRODUTOR: "Gerencia eventos, ingressos, kits e cupons",
    Perfil.FINANCEIRO: "Confere pedidos, pagamentos e reembolsos",
    Perfil.PORTARIA: "Valida ingressos e registra entradas",
    Perfil.BILHETERIA: "Registra vendas presenciais",
}
ABRANGENCIA = {p: ("Sistema: todos os espetáculos" if p in SISTEMA else "Só os espetáculos vinculados") for p in Perfil}
TELA_INICIAL = {
    Perfil.ADMINISTRADOR: "Meus eventos", Perfil.PRODUTOR: "Meus eventos", Perfil.FINANCEIRO: "Recebimentos",
    Perfil.PORTARIA: "Check-in", Perfil.BILHETERIA: "Bilheteria",
}
SEM_ESPETACULO = "Selecione pelo menos um espetáculo."
SEM_VINCULO_REATIVAR = ("Sem espetáculo válido: selecione pelo menos um espetáculo e clique em Salvar alterações "
                        "antes de reativar.")
SITUACOES = [("", "Todas"), ("ativo", "Ativo"), ("suspenso", "Suspenso")]
ROTULOS = dict(SITUACOES)


def auditar(usuario, acao, objeto_tipo, objeto_id, depois=None, antes=None, motivo=""):
    RegistroAuditoria.objects.create(usuario=usuario, acao=acao, objeto_tipo=objeto_tipo, objeto_id=str(objeto_id),
                                     antes=antes, depois=depois, motivo=motivo)


def eh_sistema(perfil):
    return perfil in SISTEMA


def eventos_validos(membro):
    """Vínculos que ainda dão acesso: espetáculos não cancelados."""
    from eventos.models import Evento

    return membro.eventos_permitidos.exclude(status=Evento.Status.CANCELADO).order_by("nome")


def alcance(perfil, eventos):
    """Texto da coluna Acesso e do resumo: Sistema, ou os espetáculos do operador."""
    if perfil not in Perfil.values:
        return ""
    if eh_sistema(perfil):
        return "Sistema"
    if not eventos:
        return "Nenhum espetáculo"
    if len(eventos) > 3:
        return f"{len(eventos)} espetáculos"
    return ", ".join(e.nome for e in eventos)


def resumo(nome, perfil, eventos):
    """Quem · perfil · abrangência, como a tela mostra antes de salvar (A1)."""
    rotulo = Perfil(perfil).label if perfil in Perfil.values else "Escolha um perfil"
    if perfil in Perfil.values and eh_sistema(perfil):
        acesso = "Sistema (todos os espetáculos)"
    elif perfil in Perfil.values and not eventos:
        acesso = "Selecione os espetáculos"
    else:
        acesso = alcance(perfil, eventos)
    return " · ".join(p for p in (nome, rotulo, acesso) if p)


# --- Lista ---

@dataclass
class Linha:
    obj: MembroEquipe
    nome: str
    email: str
    perfil: str
    situacao: str
    eventos: list
    ultimo_acesso: str = ""
    detalhe: str = ""

    @property
    def rotulo(self):
        return ROTULOS[self.situacao]

    @property
    def chave(self):
        return f"membro:{self.obj.pk}"

    @property
    def sistema(self):
        return eh_sistema(self.perfil)

    @property
    def acesso(self):
        return alcance(self.perfil, self.eventos)


def listar(q="", perfil="", situacao=""):
    from eventos.models import Evento

    linhas = []
    qs = MembroEquipe.objects.select_related("usuario").prefetch_related("eventos_permitidos").order_by("usuario__nome")
    for m in qs:
        validos = [e for e in m.eventos_permitidos.all() if e.status != Evento.Status.CANCELADO]
        validos.sort(key=lambda e: e.nome)
        acesso = datas.exibir(m.ultimo_acesso_em, FUSO) if m.ultimo_acesso_em else "Nunca entrou"
        detalhe = ""
        if m.situacao == MembroEquipe.Situacao.SUSPENSO and m.suspenso_em:
            detalhe = f"Suspenso em {datas.exibir(m.suspenso_em, FUSO)}"
        elif not eh_sistema(m.perfil) and not validos:
            detalhe = "Sem espetáculo válido: sem acesso até regularizar"
        linhas.append(Linha(m, m.usuario.nome, m.usuario.email, m.perfil, m.situacao, validos, ultimo_acesso=acesso,
                            detalhe=detalhe))
    termo = q.strip().lower()
    return [li for li in linhas
            if (not termo or termo in li.nome.lower() or termo in li.email.lower())
            and (not perfil or li.perfil == perfil) and (not situacao or li.situacao == situacao)]


def totais(linhas):
    return {s: sum(1 for li in linhas if li.situacao == s) for s in ("ativo", "suspenso")}


# --- Formulário (cadastro e edição) ---

@dataclass
class Leitura:
    erros: dict = field(default_factory=dict)
    nome: str = ""
    email: str = ""
    perfil: str = ""
    eventos: list = field(default_factory=list)
    existente: tuple = ()  # (url, rótulo) da ficha de quem já é da equipe
    conta: object = None  # conta de comprador com o mesmo e-mail, à espera da confirmação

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
        return d
    if eh_sistema(d.perfil):
        return d  # o servidor decide a abrangência: vínculos enviados são descartados
    ids = {int(x) for x in post.getlist("eventos") if x.isdecimal()}
    d.eventos = list(eventos_qs.filter(pk__in=ids).order_by("nome"))
    if not ids:
        d.erros["eventos"] = SEM_ESPETACULO
    elif len(ids) != len(d.eventos):
        d.erros["eventos"] = "Um espetáculo ficou indisponível. Confira a seleção."
    return d


def validar_novo(d):
    """E-mail de quem já é da equipe leva à ficha; de um comprador pede a confirmação da associação."""
    if "email" in d.erros:
        return d
    membro = MembroEquipe.objects.filter(usuario__email__iexact=d.email).first()
    if membro:
        ativo = membro.situacao == MembroEquipe.Situacao.ATIVO
        d.erros["email"] = "Esta pessoa já é usuária da equipe" if ativo else "Esta pessoa está com o acesso suspenso"
        d.existente = (reverse("configuracoes:equipe_membro", args=[membro.pk]),
                       "Abrir a ficha para editar" if ativo else "Abrir a ficha para revisar e reativar")
        return d
    d.conta = Usuario.objects.filter(email__iexact=d.email).first()
    return d


def _link_primeiro_acesso(usuario):
    uid = urlsafe_base64_encode(force_bytes(usuario.pk))
    return f"{settings.SITE_URL}{reverse('primeiro_acesso', args=[uid, primeiro_acesso.make_token(usuario)])}"


MODELO_ACESSO = {
    "nome": "Acesso à equipe", "assunto": "Seu acesso à equipe — Gestão de Shows",
    "corpo": ("Olá, {nome}.\n\n{quem} cadastrou você na equipe do Gestão de Shows, com o perfil {perfil}.\n"
              "Acesso: {eventos}.\n\nPara criar a sua senha e entrar, abra o link:\n{link}\n\n"
              "O link vale até {validade}. Depois, use Esqueci minha senha na tela de entrada."),
}


def enviar_primeiro_acesso(membro, quem, agora=None):
    """E-mail com o link para criar a senha, pelo modelo editável (HU-173). True se saiu.

    O link carrega o token: o log guarda só o assunto. A falha não desfaz o cadastro."""
    from uuid import uuid4

    from comunicacao.models import ModeloEmail
    from kits.servicos import _enviar as enviar_modelo
    from kits.servicos import _modelo

    agora = agora or timezone.now()
    modelo = _modelo(ModeloEmail.Codigo.CONVITE_EQUIPE, MODELO_ACESSO)
    eventos = list(eventos_validos(membro))
    valores = {"nome": membro.usuario.nome, "quem": quem.nome,
               "perfil": f"{Perfil(membro.perfil).label} ({DESCRICOES[membro.perfil].lower()})",
               "eventos": "todos os espetáculos" if eh_sistema(membro.perfil) else alcance(membro.perfil, eventos),
               "link": _link_primeiro_acesso(membro.usuario),
               "validade": datas.exibir(agora + VALIDADE_PRIMEIRO_ACESSO, FUSO)}
    ok = enviar_modelo(modelo, f"acesso:{membro.pk}:{uuid4().hex}", membro.usuario.email, valores, None)
    auditar(quem, "equipe.enviar_primeiro_acesso", "membro", membro.pk,
            {"email": membro.usuario.email, "enviado": bool(ok)})
    return bool(ok)


def sincronizar_portaria(membro, quem, agora=None):
    """A equipe da portaria de cada evento (HU-176) acompanha os vínculos da Portaria.

    Vínculo novo entra na equipe do evento com a validade de sempre (24 h depois da
    última sessão); vínculo retirado, ou perfil que deixou de ser Portaria, sai dela."""
    from eventos import publicacao
    from portaria.equipe import fim_do_acesso
    from portaria.models import AcessoPortaria

    agora = agora or timezone.now()
    ativos = AcessoPortaria.objects.filter(usuario=membro.usuario, revogado_em__isnull=True)
    vinculados = set(membro.eventos_permitidos.values_list("pk", flat=True)) if membro.perfil == Perfil.PORTARIA else set()
    ativos.exclude(evento_id__in=vinculados).update(revogado_em=agora, revogado_por=quem, atualizado_em=agora)
    for evento in eventos_validos(membro) if membro.perfil == Perfil.PORTARIA else []:
        fim = fim_do_acesso(publicacao._sessoes(evento))
        if fim is None or fim <= agora:
            continue  # sem sessão futura: a aba Portaria do evento explica
        AcessoPortaria.objects.update_or_create(evento=evento, usuario=membro.usuario,
                                                defaults={"valido_ate": fim, "revogado_em": None, "revogado_por": None})


def _aplicar_acesso(membro, d):
    membro.eventos_permitidos.set([] if eh_sistema(d.perfil) else d.eventos)


@transaction.atomic
def cadastrar(d, quem, associar=False):
    """Grava conta, perfil e vínculos numa transação. Devolve (membro, conta_nova, erros).

    Não depende de e-mail nem de aceite. Uma conta de comprador só recebe o perfil com
    a confirmação explícita (associar), e mantém senha, compras e dados pessoais."""
    usuario = Usuario.objects.select_for_update().filter(email__iexact=d.email).first()
    if usuario and MembroEquipe.objects.filter(usuario=usuario).exists():
        return None, False, {"email": "Esta pessoa já é usuária da equipe"}
    if usuario and not associar:
        return None, False, {"email": "Já existe uma conta com este e-mail. Confirme a associação abaixo"}
    nova = usuario is None
    if nova:
        try:
            with transaction.atomic():
                # Senha aleatória que ninguém conhece: a pessoa cria a dela pelo link (ou por Esqueci minha senha).
                usuario = Usuario.objects.create_user(d.email, secrets.token_urlsafe(32), nome=d.nome)
        except IntegrityError:
            return None, False, {"email": "Este e-mail acabou de ser cadastrado. Busque-o na lista"}
    membro = MembroEquipe.objects.create(usuario=usuario, perfil=d.perfil)
    _aplicar_acesso(membro, d)
    sincronizar_portaria(membro, quem)
    auditar(quem, "equipe.cadastrar", "membro", membro.pk,
            {"email": usuario.email, "perfil": d.perfil, "abrangencia": "sistema" if eh_sistema(d.perfil) else "vinculada",
             "eventos": [e.nome for e in d.eventos] if not eh_sistema(d.perfil) else [],
             "conta": "nova" if nova else "existente"})
    return membro, nova, {}


# --- Membros ---

def admins_ativos(excluir=None):
    qs = MembroEquipe.objects.filter(perfil=Perfil.ADMINISTRADOR, situacao=MembroEquipe.Situacao.ATIVO,
                                     usuario__is_active=True)
    return qs.exclude(pk=getattr(excluir, "pk", None))


def _ultimo_admin(membro):
    return (membro.perfil == Perfil.ADMINISTRADOR and membro.situacao == MembroEquipe.Situacao.ATIVO
            and not admins_ativos(excluir=membro).exists())


ULTIMO_ADMIN = "É o único Administrador ativo. Cadastre ou promova outra pessoa a Administrador antes."


@transaction.atomic
def alterar(membro, d, quem):
    """Perfil e vínculos, numa transação: se algo falhar, o acesso anterior fica.

    Perfil de sistema descarta os vínculos; Portaria e Bilheteria exigem pelo menos um
    espetáculo (ler já recusou a seleção vazia). Vale no próximo clique."""
    membro = MembroEquipe.objects.select_for_update().select_related("usuario").get(pk=membro.pk)
    if d.perfil != membro.perfil and _ultimo_admin(membro):
        return {"perfil": ULTIMO_ADMIN}
    if not eh_sistema(d.perfil) and not d.eventos:
        return {"eventos": SEM_ESPETACULO}
    antes = {"perfil": membro.perfil, "eventos": sorted(e.nome for e in membro.eventos_permitidos.all())}
    membro.perfil = d.perfil
    membro.save(update_fields=["perfil", "atualizado_em"])
    _aplicar_acesso(membro, d)
    sincronizar_portaria(membro, quem)
    depois = {"perfil": membro.perfil, "eventos": sorted(e.nome for e in membro.eventos_permitidos.all())}
    if depois != antes:
        abrangencia = "sistema" if eh_sistema(d.perfil) else "vinculada"
        auditar(quem, "equipe.alterar", "membro", membro.pk,
                depois | {"email": membro.usuario.email, "abrangencia": abrangencia}, antes)
    return {}


def mudanca_de_abrangencia(perfil_antes, vinculos_antes, perfil_depois):
    """Frase para o aviso depois de salvar, quando a abrangência muda (A1)."""
    if eh_sistema(perfil_depois) and not eh_sistema(perfil_antes):
        n = len(vinculos_antes)
        return (f"A abrangência passou a Sistema: os vínculos com {n} espetáculo{'s' if n != 1 else ''} saíram"
                if n else "A abrangência passou a Sistema")
    if not eh_sistema(perfil_depois) and eh_sistema(perfil_antes):
        return "A abrangência passou a só os espetáculos vinculados"
    return ""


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


@transaction.atomic
def reativar(membro, quem):
    """Devolve o acesso salvo. Portaria e Bilheteria só voltam com espetáculo válido. Devolve o erro."""
    membro = MembroEquipe.objects.select_for_update().select_related("usuario").get(pk=membro.pk)
    if membro.situacao != MembroEquipe.Situacao.SUSPENSO:
        return ""
    if not eh_sistema(membro.perfil) and not eventos_validos(membro).exists():
        return SEM_VINCULO_REATIVAR
    membro.situacao, membro.suspenso_em = MembroEquipe.Situacao.ATIVO, None
    membro.save(update_fields=["situacao", "suspenso_em", "atualizado_em"])
    sincronizar_portaria(membro, quem)
    auditar(quem, "equipe.reativar", "membro", membro.pk, {"email": membro.usuario.email})
    return ""


def registrar_acesso(usuario, agora=None):
    MembroEquipe.objects.filter(usuario=usuario).update(ultimo_acesso_em=agora or timezone.now())


# --- Revisão dos cadastros antigos (antes e depois da mudança para o cadastro direto) ---

def revisar(aplicar=False, quem=None, agora=None):
    """Lista (e, com aplicar, corrige) o que a regra nova muda nos cadastros existentes.

    - perfil de sistema com vínculos antigos: os vínculos saem (abrangência Sistema);
    - Portaria sem vínculo, mas na equipe da portaria de eventos: os vínculos vêm de lá;
    - Portaria e Bilheteria sem espetáculo válido: ficam sem acesso até regularizar;
    - convites pendentes: são encerrados e não podem mais ser aceitos.
    Suspensos continuam suspensos. Cada correção vai para a auditoria."""
    from portaria.models import AcessoPortaria

    agora = agora or timezone.now()
    achados = []
    with transaction.atomic():
        membros = MembroEquipe.objects.select_for_update().select_related("usuario").order_by("usuario__email")
        for m in membros:
            vinculos = list(m.eventos_permitidos.order_by("nome"))
            if eh_sistema(m.perfil) and vinculos:
                achados.append(f"{m.usuario.email} ({m.get_perfil_display()}): abrangência Sistema; "
                               f"saem os vínculos com {', '.join(e.nome for e in vinculos)}")
                if aplicar:
                    m.eventos_permitidos.clear()
                    auditar(quem, "equipe.revisar_abrangencia", "membro", m.pk,
                            {"perfil": m.perfil, "eventos": []}, {"perfil": m.perfil, "eventos": [e.nome for e in vinculos]})
                continue
            if m.perfil == Perfil.PORTARIA and not vinculos:
                da_portaria = list(AcessoPortaria.objects.filter(usuario=m.usuario, revogado_em__isnull=True,
                                                                 valido_ate__gt=agora).select_related("evento"))
                if da_portaria:
                    nomes = sorted(a.evento.nome for a in da_portaria)
                    achados.append(f"{m.usuario.email} (Portaria): vínculos trazidos da equipe da portaria: {', '.join(nomes)}")
                    if aplicar:
                        m.eventos_permitidos.set([a.evento for a in da_portaria])
                        auditar(quem, "equipe.revisar_abrangencia", "membro", m.pk,
                                {"perfil": m.perfil, "eventos": nomes}, {"perfil": m.perfil, "eventos": []})
                    continue
            if m.perfil in OPERACIONAIS and not eventos_validos(m).exists():
                situacao = " (suspenso)" if m.situacao == MembroEquipe.Situacao.SUSPENSO else ""
                achados.append(f"{m.usuario.email} ({m.get_perfil_display()}){situacao}: sem espetáculo válido; "
                               "fica sem acesso até o Administrador vincular um espetáculo")
        pendentes = ConviteEquipe.objects.select_for_update().filter(situacao=ConviteEquipe.Situacao.PENDENTE)
        for c in pendentes.order_by("email"):
            achados.append(f"Convite pendente para {c.email}: encerrado; cadastre a pessoa em Novo usuário")
            if aplicar:
                ConviteEquipe.objects.filter(pk=c.pk).update(situacao=ConviteEquipe.Situacao.CANCELADO, atualizado_em=agora)
                auditar(quem, "equipe.encerrar_convite", "convite", c.pk, {"email": c.email, "motivo": "cadastro direto"})
    return achados
