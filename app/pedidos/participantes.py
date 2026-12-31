"""Ingressos de cada pessoa: ingressos em meu nome (HU-067) e o pedido por pessoa (HU-059).

O vínculo entre o ingresso e a conta do participante é só o e-mail, comparado sem diferença de
maiúsculas, e só vale com o e-mail da conta confirmado: qualquer pessoa pode criar conta com o
e-mail de outra. Nada é copiado; a lista é montada na hora, então o e-mail corrigido pelo
comprador muda de conta na mesma hora.
"""
import unicodedata
from datetime import timedelta
from uuid import uuid4

from django.utils import timezone

from comum import datas
from comunicacao.models import EnvioEmail

from .models import Ingresso, Pedido

PAGOS = (Pedido.Situacao.CONFIRMADO, Pedido.Situacao.PARCIALMENTE_REEMBOLSADO, Pedido.Situacao.REEMBOLSADO)
VISIVEIS = (Ingresso.Situacao.DISPONIVEL, Ingresso.Situacao.USADO, Ingresso.Situacao.CANCELADO)
REENVIOS_POR_HORA = 3
PREFIXO_REENVIO = "reenvio-comprador"


class ReenvioRecusado(Exception):
    pass


def primeiro_nome(nome):
    return (nome or "").split(" ")[0] or "quem comprou"


def confirmado(usuario):
    return bool(usuario and usuario.is_authenticated and usuario.email_confirmado_em)


def _para_o_email(email):
    return (Ingresso.objects.filter(participante_email__iexact=(email or "").strip(), situacao__in=VISIVEIS,
                                    item__pedido__situacao__in=PAGOS, item__pedido__tipo=Pedido.Tipo.INGRESSOS))


def em_meu_nome(usuario):
    """Ingressos que outras pessoas compraram para o e-mail confirmado desta conta (HU-067)."""
    if not confirmado(usuario):
        return Ingresso.objects.none()
    return _para_o_email(usuario.email).exclude(item__pedido__comprador=usuario)


def aguardando_confirmacao(usuario):
    """Há ingressos para este e-mail, mas a conta ainda não confirmou o e-mail."""
    if not usuario.is_authenticated or confirmado(usuario):
        return False
    return _para_o_email(usuario.email).exclude(item__pedido__comprador=usuario).exists()


def e_participante(usuario, ingresso):
    return (confirmado(usuario) and ingresso.participante_email.strip().lower() == usuario.email.strip().lower()
            and ingresso.situacao in VISIVEIS and ingresso.item.pedido.situacao in PAGOS)


def registrar_abertura(ingresso, agora=None):
    """Só a 1ª abertura pelo participante fica guardada (HU-059)."""
    if ingresso.aberto_em is None:
        Ingresso.objects.filter(pk=ingresso.pk, aberto_em__isnull=True).update(aberto_em=agora or timezone.now())


# --- Pedido por pessoa (HU-059) ---

def _mascarar(email):
    from contas.clientes import mascarar_email

    return mascarar_email(email)


def envio(ingresso, fuso):
    """Texto do envio do e-mail do ingresso: o envio mais recente decide."""
    from .emissao import MAX_TENTATIVAS_EMAIL

    ultimo = EnvioEmail.objects.filter(ingresso=ingresso).order_by("-criado_em", "-pk").first()
    if ultimo and ultimo.situacao == EnvioEmail.Situacao.ENVIADO and ultimo.enviado_em:
        return f"Enviado em {datas.exibir(ultimo.enviado_em, fuso)}"
    if ultimo and ultimo.situacao == EnvioEmail.Situacao.FALHOU and ultimo.tentativas >= MAX_TENTATIVAS_EMAIL:
        return "Não foi possível enviar"
    return "Tentando enviar"


def pessoa(item):
    """Linha do participante no detalhe do pedido: e-mail mascarado, envio e 1ª abertura."""
    ingresso = getattr(item, "ingresso", None)
    fuso = item.sessao.evento.fuso_horario
    item.email_mascarado = _mascarar(item.participante_email)
    item.envio_texto = envio(ingresso, fuso) if ingresso and ingresso.situacao != Ingresso.Situacao.EMITINDO else ""
    if ingresso and ingresso.aberto_em:
        item.aberto_texto = f"Abriu em {datas.exibir(ingresso.aberto_em, fuso)}"
    elif ingresso and ingresso.situacao in (Ingresso.Situacao.DISPONIVEL, Ingresso.Situacao.USADO):
        item.aberto_texto = "Ainda não abriu"
    else:
        item.aberto_texto = ""
    item.reenviavel = bool(ingresso and ingresso.situacao == Ingresso.Situacao.DISPONIVEL and item.situacao == "ativo")
    return item


def reenviar(pedido, ingresso_pk, agora=None):
    """O comprador reenvia o ingresso ao e-mail do participante, até 3 vezes por hora."""
    from . import emissao

    agora = agora or timezone.now()
    ingresso = (Ingresso.objects.filter(pk=ingresso_pk, item__pedido=pedido, item__situacao="ativo")
                .select_related("item").first())
    if ingresso is None or ingresso.situacao != Ingresso.Situacao.DISPONIVEL:
        raise ReenvioRecusado("Só ingresso disponível pode ser reenviado.")
    recentes = EnvioEmail.objects.filter(ingresso=ingresso, chave_idempotencia__startswith=f"ingresso:{ingresso.pk}:{PREFIXO_REENVIO}",
                                         criado_em__gte=agora - timedelta(hours=1)).count()
    if recentes >= REENVIOS_POR_HORA:
        raise ReenvioRecusado(f"O ingresso de {ingresso.participante_nome} já foi reenviado {REENVIOS_POR_HORA} vezes nesta hora. "
                              "Tente mais tarde ou baixe o PDF e envie você mesmo.")
    situacao = emissao.enviar(ingresso.pk, chave=f"{PREFIXO_REENVIO}:{uuid4().hex}")
    if situacao != EnvioEmail.Situacao.ENVIADO:
        raise ReenvioRecusado(f"Não conseguimos enviar para {_mascarar(ingresso.participante_email)}. "
                              "Tentaremos de novo em alguns minutos.")
    return ingresso


# --- Regras de nome e e-mail na compra (HU-059) ---

def letras(nome):
    return sum(1 for c in nome if c.isalpha())


def sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto or "") if unicodedata.category(c) != "Mn").lower()


def _numeros(grupo):
    n = [str(x) for x in grupo]
    return n[0] if len(n) == 1 else f"{', '.join(n[:-1])} e {n[-1]}"


def ordenar(itens):
    """Ingressos na ordem da tela de participantes: por evento (pela 1ª sessão
    dele), depois por sessão. É a ordem dos números "Ingresso 1, 2…" (B05)."""
    itens = list(itens)
    primeira = {}
    for i in itens:
        ev = i.sessao.evento_local.evento_id
        primeira[ev] = min(primeira.get(ev, i.sessao.inicio), i.sessao.inicio)
    return sorted(itens, key=lambda i: (
        primeira[i.sessao.evento_local.evento_id], i.sessao.evento_local.evento_id, i.sessao.inicio, i.sessao_id, i.pk))


def repetidos(valores_em_ordem, sessoes=None):
    """Recebe [(nome, email)] na ordem dos ingressos. Devolve (mesmo e-mail, mesmo nome e e-mail):
    listas de grupos de números de ingresso (1, 2, ...) com 2 ou mais.

    Com ``sessoes`` (a sessão de cada ingresso), mesmo nome e e-mail só conta na
    mesma sessão: a mesma pessoa em outra sessão ou evento é o esperado
    ("Usar dados de outra sessão"), e não pede confirmação. Mesmo e-mail só
    avisa quando os nomes diferem (criança com o e-mail do responsável)."""
    sessoes = sessoes or [None] * len(valores_em_ordem)
    por_email, nomes, por_pessoa = {}, {}, {}
    for n, ((nome, email), sessao) in enumerate(zip(valores_em_ordem, sessoes, strict=True), 1):
        if not email:
            continue
        nome = sem_acento(" ".join(nome.split()))
        por_email.setdefault(email, []).append(n)
        nomes.setdefault(email, set()).add(nome)
        por_pessoa.setdefault((nome, email, sessao), []).append(n)
    iguais = [g for g in por_pessoa.values() if len(g) > 1]
    mesmo_email = [g for email, g in por_email.items() if len(g) > 1 and len(nomes[email]) > 1]
    return mesmo_email, iguais


def texto_mesmo_email(grupos):
    return [f"Os ingressos {_numeros(g)} vão para o mesmo e-mail." for g in grupos]


def texto_iguais(grupos):
    return " ".join(f"Os ingressos {_numeros(g)} estão com o mesmo nome e e-mail." for g in grupos) + \
        " É a mesma pessoa mais de uma vez?"
