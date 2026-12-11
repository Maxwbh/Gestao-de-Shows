"""Finalização da compra de ingressos (HU-050, 051, 053, 120, B05/B06/B07).

Ingressos → Participantes → Pagamento. ``continuar`` transforma o carrinho do
comprador logado num pedido reservado (``servicos.reservar_pedido``); os
ingressos saem do carrinho e voltam para ele se o comprador desistir ou se a
reserva vencer. Prazos: reserva de 5 min e 15 min para pagar, ou o que estiver
nas regras de venda (HU-112), gravados no pedido.
"""
import secrets
from datetime import timedelta

from django.db import IntegrityError, transaction

from cadastros.models import TextoLegal, VersaoTextoLegal
from configuracoes.models import ContaRecebimento, RegrasVenda
from cupons.servicos import CupomRecusado
from pagamentos import servicos as pagamentos
from pagamentos.models import Cobranca

from . import carrinho as cart
from .models import AceitePolitica, Carrinho, ItemCarrinho, Pedido
from .servicos import ItemCompra, LimitePorPedido, MeiasEsgotadas, SemLugar, reservar_pedido

RESERVA_PADRAO = 5
PAGAMENTO_PADRAO = 15
ABERTOS = (Pedido.Situacao.RESERVADO, Pedido.Situacao.AGUARDANDO_PAGAMENTO)


class NaoPodeContinuar(Exception):
    """Motivo em texto para a tela do carrinho."""


def prazos():
    regras = RegrasVenda.objects.filter(pk=1).first()
    reserva = regras.reserva_minutos if regras else RESERVA_PADRAO
    pagamento = regras.prazo_pagamento_minutos if regras else PAGAMENTO_PADRAO
    return timedelta(minutes=reserva), timedelta(minutes=pagamento)


def _novo_numero():
    return 10000 + secrets.randbelow(90000000)


def continuar(usuario, carrinho, agora):
    """Reserva todos os ingressos do carrinho num pedido (HU-050). Levanta NaoPodeContinuar."""
    if usuario.email_confirmado_em is None:
        raise NaoPodeContinuar(f"Confirme seu e-mail para continuar. Enviamos o link para {usuario.email}.")
    r = cart.resumo(carrinho, usuario, agora)
    if not r.quantidade:
        raise NaoPodeContinuar("Seu carrinho está vazio.")
    if r.problemas:
        raise NaoPodeContinuar("Remova do carrinho o que não está mais à venda: " + "; ".join(r.problemas))
    invalidos = [linha.motivo_cupom for _, _, linhas in r.grupos for linha in linhas if linha.motivo_cupom]
    if invalidos:
        cart.resumo(carrinho, usuario, agora, limpar_cupons_invalidos=True)
        raise NaoPodeContinuar(f"{invalidos[0]}. O cupom saiu do carrinho; confira o novo total.")
    itens = [
        ItemCompra(sessao=linha.item.sessao, tipo_ingresso=linha.item.tipo_ingresso, tipo_entrada=linha.item.tipo_entrada,
                   preco=linha.preco, codigo_cupom=linha.item.codigo_cupom)
        for _, _, linhas in r.grupos for linha in linhas
    ]
    reserva, _ = prazos()
    for tentativa in range(3):
        try:
            with transaction.atomic():
                pedido = reservar_pedido(usuario, itens, _novo_numero(), agora, prazo_reserva=reserva)
                carrinho.itens.all().delete()
            return pedido
        except IntegrityError:
            if tentativa == 2:
                raise
        except MeiasEsgotadas:
            raise NaoPodeContinuar("As Meias desta sessão esgotaram. Troque por Inteira ou escolha outra sessão.") from None
        except SemLugar:
            raise NaoPodeContinuar("Não há lugares para todos os ingressos escolhidos nesta sessão.") from None
        except LimitePorPedido as erro:
            raise NaoPodeContinuar(str(erro)) from None
        except CupomRecusado as erro:
            cart.resumo(carrinho, usuario, agora, limpar_cupons_invalidos=True)
            raise NaoPodeContinuar(f"{erro}. Confira o novo total antes de continuar.") from None


def devolver_ao_carrinho(pedido):
    """Os ingressos do pedido voltam ao carrinho da conta, com os cupons (desistência ou reserva vencida)."""
    carrinho, _ = Carrinho.objects.get_or_create(usuario=pedido.comprador)
    usos = {u.item_id: u.cupom.codigo for u in pedido.usos_cupom.select_related("cupom")}
    ItemCarrinho.objects.bulk_create([
        ItemCarrinho(carrinho=carrinho, sessao_id=i.sessao_id, tipo_ingresso_id=i.tipo_ingresso_id,
                     tipo_entrada_id=i.tipo_entrada_id, codigo_cupom=usos.get(i.pk, ""))
        for i in pedido.itens.filter(tipo="ingresso").order_by("pk")
    ])
    return carrinho


def voltar(pedido, api=None):
    """B05/B06 Voltar: desfaz a reserva e devolve os ingressos ao carrinho."""
    with transaction.atomic():
        if pagamentos.desistir(pedido.pk, api):
            devolver_ao_carrinho(pedido)
            return True
    return False


def atualizar(pedido, agora, api=None):
    """Expira na hora, se o prazo gravado venceu (a tarefa periódica faz o mesmo)."""
    if pedido.situacao in ABERTOS and pagamentos.expirar_pedido(pedido.pk, agora, api):
        pedido.refresh_from_db()
    return pedido


def refazer(pedido):
    """Reserva vencida: os mesmos ingressos voltam ao carrinho para tentar de novo."""
    if pedido.situacao != Pedido.Situacao.EXPIRADO or pedido.itens.filter(tipo="ingresso").count() == 0:
        return None
    return devolver_ao_carrinho(pedido)


# --- Participantes e políticas (B05) ---

def politica_vigente(evento):
    """Política própria do evento ou a padrão da produtora, a versão publicada (HU-019)."""
    base = VersaoTextoLegal.objects.filter(tipo=TextoLegal.POLITICA_EVENTO, situacao="publicada")
    if not evento.usa_politica_padrao:
        propria = base.filter(evento=evento).first()
        if propria:
            return propria
    return base.filter(evento=None).first()


def politicas(pedido):
    """[(evento, versão)] dos eventos do pedido que têm política publicada."""
    vistos, saida = set(), []
    for item in pedido.itens.filter(tipo="ingresso").select_related("sessao__evento_local__evento").order_by("sessao__inicio"):
        evento = item.sessao.evento
        if evento.pk in vistos:
            continue
        vistos.add(evento.pk)
        versao = politica_vigente(evento)
        if versao:
            saida.append((evento, versao))
    return saida


def ler_participantes(pedido, dados):
    """Valida nome e e-mail de cada ingresso e o aceite de cada política (HU-051, HU-019).

    Devolve (valores {item_pk: (nome, email)}, erros {campo: texto}).
    """
    from django.core.exceptions import ValidationError
    from django.core.validators import validate_email

    valores, erros = {}, {}
    for item in pedido.itens.filter(tipo="ingresso").order_by("pk"):
        nome = " ".join(dados.get(f"nome-{item.pk}", "").split())
        email = dados.get(f"email-{item.pk}", "").strip().lower()
        if not nome:
            erros[f"nome-{item.pk}"] = "Informe o nome do participante."
        if not email:
            erros[f"email-{item.pk}"] = "Informe o e-mail do participante."
        else:
            try:
                validate_email(email)
            except ValidationError:
                erros[f"email-{item.pk}"] = "E-mail inválido."
        valores[item.pk] = (nome, email)
    for _evento, versao in politicas(pedido):
        if not dados.get(f"politica-{versao.pk}"):
            erros[f"politica-{versao.pk}"] = "Marque o aceite desta política."
    return valores, erros


def salvar_participantes(pedido, valores, aceites, ip, agora):
    with transaction.atomic():
        for item in pedido.itens.filter(tipo="ingresso"):
            nome, email = valores[item.pk]
            item.participante_nome, item.participante_email = nome, email
            item.save(update_fields=["participante_nome", "participante_email", "atualizado_em"])
        for versao in aceites:
            AceitePolitica.objects.get_or_create(pedido=pedido, versao=versao, defaults={"aceito_em": agora, "ip": ip})


def participantes_completos(pedido):
    return not pedido.itens.filter(tipo="ingresso").filter(participante_nome="").exists() and not (
        {v.pk for _, v in politicas(pedido)} - set(pedido.aceites.values_list("versao_id", flat=True))
    )


# --- Pagamento (B06) ---

def pix_disponivel():
    conta = ContaRecebimento.objects.filter(pk=1).first()
    return bool(conta and conta.situacao == ContaRecebimento.Situacao.CONECTADA and conta.ingressos_pix)


def cobranca_aberta(pedido):
    return pedido.cobrancas.filter(situacao__in=[Cobranca.Situacao.CRIANDO, Cobranca.Situacao.CRIADA]).first()


def gerar_pix(pedido, api, agora):
    """Devolve (cobrança ou None, erro ou None). ``erro``: "recusa" ou "falha" (HU-053)."""
    _, prazo = prazos()
    Pedido.objects.filter(pk=pedido.pk).update(meio_pagamento="pix")
    try:
        return pagamentos.gerar_pix(pedido, api, agora, prazo_para_pagar=prazo), None
    except pagamentos.RecusaDaApi:
        return None, "recusa"
    except pagamentos.FalhaTemporaria:
        return None, "falha"


def confirmar_gratuito(pedido, agora):
    """HU-120: total R$ 0,00, recalculado no servidor (o gravado na reserva, com os cupons)."""
    pedido.refresh_from_db()
    if pedido.total != 0:
        return False
    return pagamentos.confirmar_gratuito(pedido.pk, agora)


def simular_pagamento(pedido, agora):
    """Só desenvolvimento: o aviso do banco, sem banco (``cobranca_api.simulacao_ligada``)."""
    from pagamentos.cobranca_api import chave_simulada

    cobranca = pedido.cobrancas.filter(situacao=Cobranca.Situacao.CRIADA).first()
    if cobranca is None:
        return None
    return pagamentos.processar_aviso(chave_simulada(), cobranca.id_externo, cobranca.valor_cobrado,
                                      {"simulado": True}, agora)
