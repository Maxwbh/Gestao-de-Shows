"""Corrigir os dados do participante (HU-061).

O comprador corrige o nome e o e-mail de um participante, para erro de digitação da mesma
pessoa, até o limite e o prazo de Regras de venda vigentes na compra (B7). O ingresso, o código e o QR Code não mudam.
Com o e-mail novo, o ingresso vai para o novo endereço, o link enviado antes deixa de abrir
(``emissao.link_acesso`` depende do e-mail) e o ingresso passa para a conta do e-mail novo
(HU-067). Cada correção fica no histórico do pedido, com quem, quando e os valores anteriores.
"""
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.utils import timezone

from comum import datas
from comunicacao.models import EnvioEmail
from configuracoes.regras import do_pedido as regras_do

from .models import CorrecaoParticipante, Ingresso, ItemPedido, Pedido
from .participantes import _mascarar, letras

PAGOS = (Pedido.Situacao.CONFIRMADO, Pedido.Situacao.PARCIALMENTE_REEMBOLSADO)


class CorrecaoRecusada(Exception):
    pass


def prazo(ingresso, regras):
    return ingresso.sessao.inicio - timedelta(hours=regras.correcao_ate_horas_antes)


def bloqueio(ingresso, regras, agora, em_reembolso=False):
    """Por que este ingresso não pode ser corrigido agora; vazio se pode."""
    fuso = ingresso.sessao.evento.fuso_horario
    if not regras.correcoes_por_ingresso:
        return "A correção dos participantes não está disponível."
    if ingresso.item.pedido.situacao not in PAGOS or ingresso.item.situacao != ItemPedido.Situacao.ATIVO \
            or ingresso.situacao != Ingresso.Situacao.DISPONIVEL or em_reembolso:
        return "Só ingresso disponível pode ser corrigido."
    if agora > prazo(ingresso, regras):
        return f"O prazo para corrigir terminou em {datas.exibir(prazo(ingresso, regras), fuso)}."
    feitas = ingresso.correcoes.count()
    if feitas >= regras.correcoes_por_ingresso:
        vezes = "1 vez" if feitas == 1 else f"{feitas} vezes"
        return f"Os dados deste ingresso já foram corrigidos {vezes}, o limite deste evento."
    return ""


def restantes(ingresso, regras):
    return max(regras.correcoes_por_ingresso - ingresso.correcoes.count(), 0)


def historico(ingresso):
    """Linhas do histórico: quando e o que mudou, com os e-mails mascarados."""
    fuso = ingresso.sessao.evento.fuso_horario
    linhas = []
    for c in ingresso.correcoes.all():
        mudou = []
        if c.nome_antes != c.nome_depois:
            mudou.append(f"nome {c.nome_antes} → {c.nome_depois}")
        if c.email_antes != c.email_depois:
            mudou.append(f"e-mail {_mascarar(c.email_antes)} → {_mascarar(c.email_depois)}")
        linhas.append(f"Corrigido em {datas.exibir(c.criado_em, fuso)}: {'; '.join(mudou)}")
    return linhas


def marcar(item, regras, agora):
    """Na linha do pedido por pessoa: se dá para corrigir e o histórico."""
    ingresso = getattr(item, "ingresso", None)
    item.corrigivel = bool(ingresso) and not bloqueio(ingresso, regras, agora, getattr(item, "em_reembolso", False))
    item.correcoes_texto = historico(ingresso) if ingresso else []
    return item


def ler(post):
    return {"nome": " ".join((post.get("nome") or "").split())[:150], "email": (post.get("email") or "").strip().lower()[:254]}


def validar(dados, ingresso):
    erros = {}
    if letras(dados["nome"]) < 2:
        erros["nome"] = "Informe pelo menos 2 letras no nome."
    try:
        validate_email(dados["email"])
    except ValidationError:
        erros["email"] = "Informe um e-mail válido, como nome@exemplo.com."
    if not erros and dados["nome"] == ingresso.participante_nome and dados["email"] == ingresso.participante_email.lower():
        erros["geral"] = "Nada mudou. Altere o nome ou o e-mail para corrigir."
    return erros


def corrigir(pedido, ingresso_pk, usuario, dados, agora=None):
    """Grava a correção e manda o ingresso ao e-mail (novo ou o mesmo) depois do commit."""
    from financeiro import reembolsos

    from . import emissao

    agora = agora or timezone.now()
    regras = regras_do(pedido)
    with transaction.atomic():
        ingresso = (Ingresso.objects.select_for_update().select_related("item__pedido", "sessao__evento_local__evento")
                    .filter(pk=ingresso_pk, item__pedido=pedido).first())
        if ingresso is None:
            raise CorrecaoRecusada("Ingresso não encontrado neste pedido.")
        motivo = bloqueio(ingresso, regras, agora, ingresso.item_id in reembolsos._em_reembolso(pedido))
        if motivo:
            raise CorrecaoRecusada(motivo)
        erros = validar(dados, ingresso)
        if erros:
            return None, erros
        c = CorrecaoParticipante.objects.create(
            ingresso=ingresso, usuario=usuario, nome_antes=ingresso.participante_nome, nome_depois=dados["nome"],
            email_antes=ingresso.participante_email, email_depois=dados["email"])
        Ingresso.objects.filter(pk=ingresso.pk).update(participante_nome=dados["nome"], participante_email=dados["email"])
        ItemPedido.objects.filter(pk=ingresso.item_id).update(participante_nome=dados["nome"], participante_email=dados["email"])
        # Tentativas que falharam para outro endereço não são mais retomadas (o histórico fica).
        EnvioEmail.objects.filter(ingresso=ingresso, situacao__in=[EnvioEmail.Situacao.FALHOU, EnvioEmail.Situacao.PENDENTE]).exclude(
            destinatario_email__iexact=dados["email"]).update(situacao=EnvioEmail.Situacao.CANCELADO,
                                                              erro="Destinatário corrigido depois desta tentativa.")
        transaction.on_commit(lambda: emissao.enviar(ingresso.pk, chave=f"correcao:{c.pk}"))
    return c, {}
