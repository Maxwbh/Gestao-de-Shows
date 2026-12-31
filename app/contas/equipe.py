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

from . import permissoes
from .models import AcessoEspetaculo, ConviteEquipe, MembroEquipe, Perfil, Usuario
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
SEM_VINCULO_REATIVAR = ("Sem espetáculo válido na Portaria ou na Bilheteria: libere pelo menos um espetáculo e "
                        "clique em Salvar alterações antes de reativar.")
SITUACOES = [("", "Todas"), ("ativo", "Ativo"), ("suspenso", "Inativo")]
ROTULOS = dict(SITUACOES)


def auditar(usuario, acao, objeto_tipo, objeto_id, depois=None, antes=None, motivo=""):
    RegistroAuditoria.objects.create(usuario=usuario, acao=acao, objeto_tipo=objeto_tipo, objeto_id=str(objeto_id),
                                     antes=antes, depois=depois, motivo=motivo)


def eh_sistema(perfil):
    return perfil in Perfil.values and Perfil(perfil) in SISTEMA


def ordenar(perfis):
    return permissoes.ordenar(perfis)


def rotulos(perfis):
    return " · ".join(Perfil(p).label for p in ordenar(perfis))


def acessos_validos(membro):
    """Permissões que ainda dão acesso, por perfil operacional que a pessoa tem: espetáculos não cancelados."""
    from eventos.models import Evento

    por_perfil = {p: [] for p in ordenar(membro.perfis) if p in OPERACIONAIS}
    for a in (membro.acessos.select_related("evento").exclude(evento__status=Evento.Status.CANCELADO)
              .order_by("evento__nome")):
        if Perfil(a.perfil) in por_perfil:
            por_perfil[Perfil(a.perfil)].append(a.evento)
    return por_perfil


def eventos_validos(membro):
    """Espetáculos liberados em algum perfil operacional (sem repetir)."""
    vistos = {}
    for eventos in acessos_validos(membro).values():
        for e in eventos:
            vistos.setdefault(e.pk, e)
    return sorted(vistos.values(), key=lambda e: e.nome)


def _nomes(eventos):
    if len(eventos) > 3:
        return f"{len(eventos)} espetáculos"
    return ", ".join(e.nome for e in eventos)


def alcance(perfis, acessos):
    """Coluna Espetáculos autorizados: Sistema, ou a contagem por perfil operacional."""
    perfis = ordenar(perfis)
    if not perfis:
        return ""
    operacionais = [p for p in perfis if p in OPERACIONAIS]
    partes = ["Sistema"] if any(eh_sistema(p) for p in perfis) else []
    for p in operacionais:
        n = len(acessos.get(p, []))
        if not n:
            partes.append(f"Nenhum espetáculo na {p.label}")
        elif len(operacionais) == 1 and not partes:
            partes.append(f"{n} espetáculo{'s' if n != 1 else ''}")
        else:
            partes.append(f"{n} espetáculo{'s' if n != 1 else ''} na {p.label}")
    return " · ".join(partes)


def resumo(nome, perfis, acessos):
    """Quem · perfis · abrangência, como a tela mostra antes de salvar (A1)."""
    perfis = ordenar(perfis)
    if not perfis:
        return " · ".join(p for p in (nome, "Escolha pelo menos um perfil") if p)
    partes = [nome] if nome else []
    sistema = [p.label for p in perfis if eh_sistema(p)]
    if sistema:
        partes.append(f"{', '.join(sistema)} (todos os espetáculos)")
    for p in perfis:
        if p in OPERACIONAIS:
            eventos = acessos.get(p, [])
            partes.append(f"{p.label} em {_nomes(eventos)}" if eventos else f"{p.label}: selecione os espetáculos")
    return " · ".join(partes)


# --- Lista ---

@dataclass
class Linha:
    obj: MembroEquipe
    nome: str
    email: str
    perfis: list
    situacao: str
    acessos: dict
    ultimo_acesso: str = ""
    detalhe: str = ""

    @property
    def rotulo(self):
        return ROTULOS[self.situacao]

    @property
    def chave(self):
        return f"membro:{self.obj.pk}"

    @property
    def rotulos_perfis(self):
        return rotulos(self.perfis)

    @property
    def acesso(self):
        return alcance(self.perfis, self.acessos)

    @property
    def operacional(self):
        return any(p in OPERACIONAIS for p in self.perfis)

    @property
    def espetaculos(self):
        """(perfil, eventos) de cada perfil operacional, para o detalhe da coluna."""
        return [(Perfil(p).label, e) for p, e in self.acessos.items() if e]


def listar(q="", perfil="", situacao=""):
    linhas = []
    qs = MembroEquipe.objects.select_related("usuario").order_by("usuario__nome")
    for m in qs:
        acessos = acessos_validos(m)
        acesso = datas.exibir(m.ultimo_acesso_em, FUSO) if m.ultimo_acesso_em else "Nunca entrou"
        detalhe = ""
        if m.situacao == MembroEquipe.Situacao.SUSPENSO and m.suspenso_em:
            detalhe = f"Inativo desde {datas.exibir(m.suspenso_em, FUSO)}"
        elif any(not e for e in acessos.values()):
            detalhe = "Perfil operacional sem espetáculo válido: sem acesso nele até regularizar"
        linhas.append(Linha(m, m.usuario.nome, m.usuario.email, ordenar(m.perfis), m.situacao, acessos,
                            ultimo_acesso=acesso, detalhe=detalhe))
    termo = q.strip().lower()
    return [li for li in linhas
            if (not termo or termo in li.nome.lower() or termo in li.email.lower())
            and (not perfil or perfil in li.perfis) and (not situacao or li.situacao == situacao)]


def totais(linhas):
    return {s: sum(1 for li in linhas if li.situacao == s) for s in ("ativo", "suspenso")}


# --- Formulário (cadastro e edição) ---

@dataclass
class Leitura:
    erros: dict = field(default_factory=dict)
    nome: str = ""
    email: str = ""
    telefone: str = ""
    ativo: bool = True
    perfis: list = field(default_factory=list)
    acessos: dict = field(default_factory=dict)  # perfil operacional -> espetáculos marcados
    linhas: list = field(default_factory=list)  # espetáculos na tabela de permissões, na ordem em que entraram
    adicionou: bool = False  # Adicionar sem JavaScript: só redesenha a tabela
    existente: tuple = ()  # (url, rótulo) da ficha de quem já é da equipe
    conta: object = None  # conta de comprador com o mesmo e-mail, à espera da confirmação

    @property
    def ok(self):
        return not self.erros

    @property
    def operacionais(self):
        return [p for p in self.perfis if p in OPERACIONAIS]

    def marcado(self, evento, perfil):
        return any(e.pk == evento.pk for e in self.acessos.get(perfil, []))


def formatar_telefone(bruto):
    """(31) 99999-9999 ou (31) 3333-4444. Devolve (texto, erro)."""
    digitos = "".join(c for c in bruto or "" if c.isdigit())
    if not digitos:
        return "", ""
    if digitos.startswith("55") and len(digitos) in (12, 13):
        digitos = digitos[2:]
    if len(digitos) not in (10, 11) or digitos[0] == "0":
        return bruto.strip(), "Informe DDD e número, ex.: (31) 99999-9999"
    meio = 7 if len(digitos) == 11 else 6
    return f"({digitos[:2]}) {digitos[2:meio]}-{digitos[meio:]}", ""


def ler(post, eventos_qs, com_contato=True):
    d = Leitura(nome=(post.get("nome") or "").strip(), email=(post.get("email") or "").strip().lower(),
                ativo=post.get("ativo") == "1")
    d.telefone, erro_tel = formatar_telefone(post.get("telefone"))
    if erro_tel:
        d.erros["telefone"] = erro_tel
    if com_contato:
        if not d.nome:
            d.erros["nome"] = "Informe o nome"
        try:
            validate_email(d.email)
        except Exception:  # noqa: BLE001
            d.erros["email"] = "Informe um e-mail válido, ex.: nome@escola.com.br"
    d.perfis = ordenar(p for p in post.getlist("perfis") if p in Perfil.values)
    ids = [int(x) for x in post.getlist("linha") if x.isdecimal()]
    novo = post.get("novo_evento") or ""
    if post.get("acao") == "adicionar":
        d.adicionou = True
        if novo.isdecimal() and int(novo) not in ids:
            ids.append(int(novo))
    remover = post.get("remover") or ""
    if remover.isdecimal():
        d.adicionou = True  # Remover sem JavaScript também só redesenha a tabela
        ids = [i for i in ids if i != int(remover)]
    ids = list(dict.fromkeys(ids))
    eventos = {e.pk: e for e in eventos_qs.filter(pk__in=ids)}
    d.linhas = [eventos[i] for i in ids if i in eventos]
    if len(d.linhas) != len(ids):
        d.erros["acessos"] = "Um espetáculo ficou indisponível. Confira a lista."
    for p in d.operacionais:
        marcados = {int(x) for x in post.getlist(p.value) if x.isdecimal()}
        if d.adicionou and novo.isdecimal() and len(d.operacionais) == 1:
            marcados.add(int(novo))  # com um só perfil operacional, o espetáculo novo já entra marcado
        d.acessos[p] = [e for e in d.linhas if e.pk in marcados]
    if not d.perfis:
        d.erros["perfis"] = "Escolha pelo menos um perfil"
    elif not d.adicionou:
        sem = [p.label for p in d.operacionais if not d.acessos[p]]
        if sem and "acessos" not in d.erros:
            d.erros["acessos"] = (f"Marque pelo menos um espetáculo na coluna {sem[0]}" if len(sem) == 1 else
                                  f"Marque pelo menos um espetáculo nas colunas {' e '.join(sem)}")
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
    acessos = acessos_validos(membro)
    valores = {"nome": membro.usuario.nome, "quem": quem.nome,
               "perfil": "; ".join(f"{p.label} ({DESCRICOES[p].lower()})" for p in ordenar(membro.perfis)),
               "eventos": resumo("", membro.perfis, acessos),
               "link": _link_primeiro_acesso(membro.usuario),
               "validade": datas.exibir(agora + VALIDADE_PRIMEIRO_ACESSO, FUSO)}
    ok = enviar_modelo(modelo, f"acesso:{membro.pk}:{uuid4().hex}", membro.usuario.email, valores, None)
    auditar(quem, "equipe.enviar_primeiro_acesso", "membro", membro.pk,
            {"email": membro.usuario.email, "enviado": bool(ok)})
    return bool(ok)


def sincronizar_portaria(membro, quem, agora=None):
    """A equipe da portaria de cada evento (HU-176) acompanha as permissões de Portaria.

    Permissão nova entra na equipe do evento com a validade de sempre (24 h depois da
    última sessão); permissão retirada, ou o perfil Portaria retirado, sai dela."""
    from eventos import publicacao
    from portaria.equipe import fim_do_acesso
    from portaria.models import AcessoPortaria

    agora = agora or timezone.now()
    ativos = AcessoPortaria.objects.filter(usuario=membro.usuario, revogado_em__isnull=True)
    portaria = acessos_validos(membro).get(Perfil.PORTARIA, [])
    ativos.exclude(evento_id__in=[e.pk for e in portaria]).update(revogado_em=agora, revogado_por=quem, atualizado_em=agora)
    for evento in portaria:
        fim = fim_do_acesso(publicacao._sessoes(evento))
        if fim is None or fim <= agora:
            continue  # sem sessão futura: a aba Portaria do evento explica
        AcessoPortaria.objects.update_or_create(evento=evento, usuario=membro.usuario,
                                                defaults={"valido_ate": fim, "revogado_em": None, "revogado_por": None})


def _foto(membro):
    """Perfis e permissões, para a auditoria (nomes dos espetáculos, sem dado pessoal além do e-mail)."""
    acessos = {}
    for a in membro.acessos.select_related("evento").order_by("evento__nome"):
        acessos.setdefault(a.perfil, []).append(a.evento.nome)
    return {"perfis": [p.value for p in ordenar(membro.perfis)], "acessos": acessos}


def _aplicar_acesso(membro, d, quem):
    """Grava as permissões por espetáculo: concede as novas, revoga as que saíram, sem duplicar.

    Devolve (concedidas, revogadas) como listas de (perfil, nome do espetáculo)."""
    queria = {(p.value, e.pk): e for p in d.operacionais for e in d.acessos.get(p, [])}
    atuais = {(a.perfil, a.evento_id): a for a in membro.acessos.select_related("evento")}
    revogadas = [(a.perfil, a.evento.nome) for chave, a in atuais.items() if chave not in queria]
    membro.acessos.filter(pk__in=[a.pk for chave, a in atuais.items() if chave not in queria]).delete()
    novas = [AcessoEspetaculo(membro=membro, evento=e, perfil=p, concedido_por=quem)
             for (p, _), e in queria.items() if (p, e.pk) not in atuais]
    AcessoEspetaculo.objects.bulk_create(novas, ignore_conflicts=True)
    return sorted((a.perfil, a.evento.nome) for a in novas), sorted(revogadas)


@transaction.atomic
def cadastrar(d, quem, associar=False):
    """Grava conta, perfis e permissões numa transação. Devolve (membro, conta_nova, erros).

    Não depende de e-mail nem de aceite. Uma conta de comprador só recebe os perfis com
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
    situacao = MembroEquipe.Situacao.ATIVO if d.ativo else MembroEquipe.Situacao.SUSPENSO
    membro = MembroEquipe.objects.create(usuario=usuario, perfis=[p.value for p in d.perfis], telefone=d.telefone,
                                         situacao=situacao, suspenso_em=None if d.ativo else timezone.now())
    _aplicar_acesso(membro, d, quem)
    sincronizar_portaria(membro, quem)
    auditar(quem, "equipe.cadastrar", "membro", membro.pk,
            _foto(membro) | {"email": usuario.email, "situacao": situacao, "conta": "nova" if nova else "existente"})
    return membro, nova, {}


# --- Membros ---

def admins_ativos(excluir=None):
    qs = MembroEquipe.objects.filter(perfis__contains=[Perfil.ADMINISTRADOR], situacao=MembroEquipe.Situacao.ATIVO,
                                     usuario__is_active=True)
    return qs.exclude(pk=getattr(excluir, "pk", None))


def _ultimo_admin(membro):
    return (Perfil.ADMINISTRADOR in membro.perfis and membro.situacao == MembroEquipe.Situacao.ATIVO
            and not admins_ativos(excluir=membro).exists())


ULTIMO_ADMIN = "É o único Administrador ativo. Cadastre ou promova outra pessoa a Administrador antes."


@transaction.atomic
def alterar(membro, d, quem):
    """Telefone, perfis e permissões, numa transação: se algo falhar, o acesso anterior fica.

    As permissões de um perfil retirado saem junto. Portaria e Bilheteria exigem pelo
    menos um espetáculo (ler já recusou a coluna vazia). Vale no próximo clique.
    Devolve (erros, concedidas, revogadas)."""
    membro = MembroEquipe.objects.select_for_update().select_related("usuario").get(pk=membro.pk)
    if Perfil.ADMINISTRADOR not in d.perfis and _ultimo_admin(membro):
        return {"perfis": ULTIMO_ADMIN}, [], []
    if any(not d.acessos.get(p) for p in d.operacionais):
        return {"acessos": "Marque pelo menos um espetáculo em cada perfil operacional"}, [], []
    antes = _foto(membro) | {"telefone": bool(membro.telefone)}
    membro.perfis = [p.value for p in d.perfis]
    mudou_telefone = membro.telefone != d.telefone
    membro.telefone = d.telefone
    membro.save(update_fields=["perfis", "telefone", "atualizado_em"])
    concedidas, revogadas = _aplicar_acesso(membro, d, quem)
    sincronizar_portaria(membro, quem)
    depois = _foto(membro) | {"telefone": bool(membro.telefone)}
    if depois != antes or mudou_telefone:
        # O telefone não vai para a auditoria: só o fato de existir (LGPD, minimização).
        auditar(quem, "equipe.alterar", "membro", membro.pk,
                depois | {"email": membro.usuario.email, "concedidas": concedidas, "revogadas": revogadas}, antes)
    return {}, concedidas, revogadas


@transaction.atomic
def liberar(membro, evento, perfil, quem):
    """Libera um espetáculo num perfil operacional que a pessoa já tem, sem mexer no resto. Devolve o erro."""
    membro = MembroEquipe.objects.select_for_update().select_related("usuario").get(pk=membro.pk)
    if perfil not in Perfil.values or Perfil(perfil) not in OPERACIONAIS or perfil not in membro.perfis:
        return "Escolha Portaria ou Bilheteria entre os perfis da pessoa."
    _, criado = AcessoEspetaculo.objects.get_or_create(membro=membro, evento=evento, perfil=perfil,
                                                       defaults={"concedido_por": quem})
    if not criado:
        return f"{membro.usuario.nome} já tem {evento.nome} na {Perfil(perfil).label}."
    sincronizar_portaria(membro, quem)
    auditar(quem, "equipe.liberar_espetaculo", "membro", membro.pk,
            {"email": membro.usuario.email, "perfil": perfil, "evento": evento.nome})
    return ""


@transaction.atomic
def liberar_varios(membro, evento, perfis, quem):
    """Liberar espetáculo em uma ou nas duas funções. Libera o que faltar; erro só se nada for novo.
    Devolve (erro, perfis liberados)."""
    feitos, erros = [], []
    validos = ordenar([p for p in perfis if p in Perfil.values])
    for perfil in [p.value for p in validos] or list(perfis[:1]):
        erro = liberar(membro, evento, perfil, quem)
        (erros if erro else feitos).append(erro or perfil)
    if feitos:
        return "", feitos
    return " ".join(erros) or "Escolha Portaria ou Bilheteria entre os perfis da pessoa.", []


def mudanca_de_perfis(antes, depois, revogadas):
    """Frase para o aviso depois de salvar: perfis que entraram ou saíram e permissões revogadas."""
    entraram = [p.label for p in ordenar(depois) if p not in antes]
    sairam = [p.label for p in ordenar(antes) if p not in depois]
    partes = []
    if entraram:
        partes.append(f"Perfil adicionado: {', '.join(entraram)}")
    if sairam:
        partes.append(f"Perfil retirado: {', '.join(sairam)}")
    if revogadas:
        n = len(revogadas)
        partes.append(f"{n} permissão{'ões' if n != 1 else ''} por espetáculo revogada{'s' if n != 1 else ''}"
                      .replace("permissãoões", "permissões"))
    return ". ".join(partes)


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
    """Devolve o acesso salvo. Perfil operacional só volta com espetáculo válido. Devolve o erro."""
    membro = MembroEquipe.objects.select_for_update().select_related("usuario").get(pk=membro.pk)
    if membro.situacao != MembroEquipe.Situacao.SUSPENSO:
        return ""
    if any(not e for e in acessos_validos(membro).values()):
        return SEM_VINCULO_REATIVAR
    membro.situacao, membro.suspenso_em = MembroEquipe.Situacao.ATIVO, None
    membro.save(update_fields=["situacao", "suspenso_em", "atualizado_em"])
    sincronizar_portaria(membro, quem)
    auditar(quem, "equipe.reativar", "membro", membro.pk, {"email": membro.usuario.email})
    return ""


def historico(membro, limite=30):
    """Concessões, revogações e mudanças do cadastro, do mais novo ao mais antigo."""
    return list(RegistroAuditoria.objects.filter(objeto_tipo="membro", objeto_id=str(membro.pk))
                .select_related("usuario").order_by("-em")[:limite])


def registrar_acesso(usuario, agora=None):
    MembroEquipe.objects.filter(usuario=usuario).update(ultimo_acesso_em=agora or timezone.now())


# --- Revisão dos cadastros antigos (antes e depois da mudança para o cadastro direto) ---

def revisar(aplicar=False, quem=None, agora=None):
    """Lista (e, com aplicar, corrige) o que a regra de perfis múltiplos muda nos cadastros existentes.

    - permissão de um perfil que a pessoa não tem: sai (não dava acesso);
    - Portaria sem permissão, mas na equipe da portaria de eventos: as permissões vêm de lá;
    - Portaria e Bilheteria sem espetáculo válido: ficam sem acesso nesse perfil até regularizar;
    - convites pendentes: são encerrados e não podem mais ser aceitos.
    Suspensos continuam suspensos. Cada correção vai para a auditoria."""
    from portaria.models import AcessoPortaria

    agora = agora or timezone.now()
    achados = []
    with transaction.atomic():
        membros = MembroEquipe.objects.select_for_update().select_related("usuario").order_by("usuario__email")
        for m in membros:
            perfis = rotulos(m.perfis) or "sem perfil"
            sobras = list(m.acessos.exclude(perfil__in=m.perfis).select_related("evento").order_by("evento__nome"))
            if sobras:
                achados.append(f"{m.usuario.email} ({perfis}): saem as permissões sem o perfil: "
                               f"{', '.join(f'{a.evento.nome} ({Perfil(a.perfil).label})' for a in sobras)}")
                if aplicar:
                    antes = _foto(m)
                    m.acessos.filter(pk__in=[a.pk for a in sobras]).delete()
                    auditar(quem, "equipe.revisar_abrangencia", "membro", m.pk, _foto(m), antes)
            if Perfil.PORTARIA in m.perfis and not m.acessos.filter(perfil=Perfil.PORTARIA).exists():
                da_portaria = list(AcessoPortaria.objects.filter(usuario=m.usuario, revogado_em__isnull=True,
                                                                 valido_ate__gt=agora).select_related("evento"))
                if da_portaria:
                    nomes = sorted(a.evento.nome for a in da_portaria)
                    achados.append(f"{m.usuario.email} (Portaria): permissões trazidas da equipe da portaria: {', '.join(nomes)}")
                    if aplicar:
                        antes = _foto(m)
                        AcessoEspetaculo.objects.bulk_create(
                            [AcessoEspetaculo(membro=m, evento=a.evento, perfil=Perfil.PORTARIA, concedido_por=quem)
                             for a in da_portaria], ignore_conflicts=True)
                        auditar(quem, "equipe.revisar_abrangencia", "membro", m.pk, _foto(m), antes)
                    continue
            vazios = [p.label for p, e in acessos_validos(m).items() if not e]
            if vazios:
                situacao = " (suspenso)" if m.situacao == MembroEquipe.Situacao.SUSPENSO else ""
                achados.append(f"{m.usuario.email} ({perfis}){situacao}: sem espetáculo válido na {' e na '.join(vazios)}; "
                               "fica sem acesso nesse perfil até o Administrador liberar um espetáculo")
        pendentes = ConviteEquipe.objects.select_for_update().filter(situacao=ConviteEquipe.Situacao.PENDENTE)
        for c in pendentes.order_by("email"):
            achados.append(f"Convite pendente para {c.email}: encerrado; cadastre a pessoa em Novo usuário")
            if aplicar:
                ConviteEquipe.objects.filter(pk=c.pk).update(situacao=ConviteEquipe.Situacao.CANCELADO, atualizado_em=agora)
                auditar(quem, "equipe.encerrar_convite", "convite", c.pk, {"email": c.email, "motivo": "cadastro direto"})
    return achados
