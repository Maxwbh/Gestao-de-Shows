"""Chargeback: registro manual pelo Financeiro (HU-084).

A Cobranca-API e o C6 não avisam a contestação ao sistema: o banco avisa a produtora, e o
Financeiro registra o chargeback pelo nº do pedido (usuário, 21/12/2026). O registro:

- bloqueia o pedido (situação ``chargeback``): o valor sai do caixa e dos recebimentos;
- cancela os ingressos sem entrada, que passam a ser recusados na portaria;
- cancela os cupons ativos do kit;
- avisa Administrador e Financeiro por e-mail, sem dados pessoais do comprador;
- fica na auditoria.

Ganha a contestação, tudo volta como estava. Perdida, os lugares dos ingressos bloqueados
voltam à venda e o pedido fica como contestado.
"""
from datetime import date

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import F

from comum.datas import exibir
from contas.models import MembroEquipe, Perfil, Usuario
from cupons.models import Cupom
from pedidos.carrinho import brl
from pedidos.models import Ingresso, ItemPedido, Pedido
from privacidade.models import RegistroAuditoria

from .models import Chargeback

P = Pedido.Situacao
CONTESTAVEIS = [P.CONFIRMADO, P.PARCIALMENTE_REEMBOLSADO]


class ChargebackRecusado(Exception):
    pass


def meio(pedido):
    from .reembolsos import meio as meio_do_pedido

    return meio_do_pedido(pedido)


def conferir(pedido):
    """Motivo para não registrar, ou ''."""
    if pedido.situacao not in CONTESTAVEIS:
        return f"O pedido #{pedido.numero} está {pedido.get_situacao_display().lower()}: só pedido pago pode ter chargeback."
    from .models import Reembolso
    from .reembolsos import ABERTOS

    if Reembolso.objects.filter(pedido=pedido, situacao__in=ABERTOS).exists():
        return f"O pedido #{pedido.numero} tem reembolso em andamento: conclua ou recuse o reembolso antes do chargeback."
    if meio(pedido) != "cartao":
        return f"O pedido #{pedido.numero} não foi pago com cartão pelo link: chargeback é contestação do cartão."
    return ""


def ler(post, pedido):
    """Valida o formulário. Devolve (dados, erros)."""
    from comum.datas import ler_data

    d = {"valor": post.get("valor", "").strip(), "avisado_em": post.get("avisado_em", "").strip(),
         "motivo": " ".join(post.get("motivo", "").split())}
    erros = {}
    from ingressos.servicos import ler_dinheiro

    valor = ler_dinheiro(d["valor"])
    if valor is None or valor <= 0:
        erros["valor"] = "Informe o valor contestado, ex.: 160,00"
    elif valor > pedido.total:
        erros["valor"] = f"O valor passa do total do pedido ({brl(pedido.total)})"
    dia = ler_data(d["avisado_em"])
    if dia is None:
        erros["avisado_em"] = "Informe a data no formato dd/mm/aaaa"
    elif dia > date.today():
        erros["avisado_em"] = "A data não pode ser futura"
    if len(d["motivo"]) < 5:
        erros["motivo"] = "Informe o motivo ou o código que o banco informou"
    d["valor_decimal"], d["dia"] = valor, dia
    return d, erros


def _auditar(usuario, acao, pedido, depois):
    RegistroAuditoria.objects.create(usuario=usuario, acao=acao, objeto_tipo="pedido", objeto_id=str(pedido.pk), depois=depois)


def registrar(pedido, dados, usuario, agora):
    """Bloqueia o pedido, os ingressos sem entrada e os cupons do kit. Levanta ChargebackRecusado."""
    with transaction.atomic():
        pedido = Pedido.objects.select_for_update().get(pk=pedido.pk)
        motivo = conferir(pedido)
        if motivo:
            raise ChargebackRecusado(motivo)
        ingressos = list(Ingresso.objects.filter(item__pedido=pedido, item__situacao=ItemPedido.Situacao.ATIVO).exclude(
            situacao__in=[Ingresso.Situacao.USADO, Ingresso.Situacao.CANCELADO]).values_list("pk", "situacao"))
        cupons = list(Cupom.objects.filter(kit_vendido__pedido=pedido).exclude(
            situacao__in=[Cupom.Situacao.CANCELADO, Cupom.Situacao.EXPIRADO]).values_list("pk", "situacao"))
        Ingresso.objects.filter(pk__in=[pk for pk, _ in ingressos]).update(
            situacao=Ingresso.Situacao.CANCELADO, cancelado_em=agora, atualizado_em=agora)
        Cupom.objects.filter(pk__in=[pk for pk, _ in cupons]).update(situacao=Cupom.Situacao.CANCELADO, atualizado_em=agora)
        cb = Chargeback.objects.create(
            pedido=pedido, valor=dados["valor_decimal"], avisado_em=dados["dia"], motivo=dados["motivo"][:1000],
            situacao_pedido_antes=pedido.situacao, registrado_por=usuario,
            bloqueados={"ingressos": dict(ingressos), "cupons": dict(cupons)})
        Pedido.objects.filter(pk=pedido.pk).update(situacao=P.CHARGEBACK)
        _auditar(usuario, "financeiro.chargeback_registrar", pedido, {
            "chargeback": cb.pk, "valor": str(cb.valor), "ingressos_bloqueados": len(ingressos), "cupons_bloqueados": len(cupons)})
        transaction.on_commit(lambda: avisar(cb.pk))
    return cb


def _decidir(cb, usuario, nota, agora, situacao):
    if Chargeback.objects.filter(pk=cb.pk, situacao=Chargeback.Situacao.ABERTO).update(
            situacao=situacao, decidido_por=usuario, decidido_em=agora, nota_decisao=(nota or "").strip()[:1000]) != 1:
        raise ChargebackRecusado("Este chargeback já foi decidido.")


def ganho(cb, usuario, nota, agora):
    """Contestação ganha: o pedido, os ingressos e os cupons voltam como estavam."""
    with transaction.atomic():
        _decidir(cb, usuario, nota, agora, Chargeback.Situacao.GANHO)
        for pk, antes in cb.bloqueados.get("ingressos", {}).items():
            Ingresso.objects.filter(pk=pk, situacao=Ingresso.Situacao.CANCELADO).update(
                situacao=antes, cancelado_em=None, atualizado_em=agora)
        for pk, antes in cb.bloqueados.get("cupons", {}).items():
            cupom = Cupom.objects.select_related("item_kit").filter(pk=pk, situacao=Cupom.Situacao.CANCELADO).first()
            if cupom is None:
                continue
            item = cupom.item_kit
            if antes == Cupom.Situacao.DESCONTO_A_DEFINIR and item and item.tipo_desconto != Cupom.Situacao.DESCONTO_A_DEFINIR:
                # O desconto foi definido durante a contestação: o cupom volta já com ele.
                Cupom.objects.filter(pk=pk).update(situacao=Cupom.Situacao.ATIVO, tipo_desconto=item.tipo_desconto,
                                                   valor_desconto=item.valor_desconto, atualizado_em=agora)
            else:
                Cupom.objects.filter(pk=pk).update(situacao=antes, atualizado_em=agora)
        Pedido.objects.filter(pk=cb.pedido_id, situacao=P.CHARGEBACK).update(situacao=cb.situacao_pedido_antes)
        _auditar(usuario, "financeiro.chargeback_ganho", cb.pedido, {"chargeback": cb.pk})


def perdido(cb, usuario, nota, agora):
    """Contestação perdida: os lugares dos ingressos bloqueados voltam à venda."""
    from eventos.models import Sessao
    from ingressos.models import EstoqueSessao
    from kits.models import Kit

    with transaction.atomic():
        _decidir(cb, usuario, nota, agora, Chargeback.Situacao.PERDIDO)
        for item in ItemPedido.objects.filter(ingresso__pk__in=list(cb.bloqueados.get("ingressos", {}))):
            Sessao.objects.liberar_lugares(item.sessao_id, 1)
            EstoqueSessao.objects.liberar(item.tipo_ingresso_id, item.sessao_id, 1, int(item.conta_no_maximo_meias))
        kits = ItemPedido.objects.filter(pedido=cb.pedido, tipo=ItemPedido.Tipo.KIT, situacao=ItemPedido.Situacao.ATIVO)
        for item in kits:
            Kit.objects.filter(pk=item.kit_id, ocupados__gte=1).update(ocupados=F("ocupados") - 1)
        ItemPedido.objects.filter(pedido=cb.pedido, situacao=ItemPedido.Situacao.ATIVO).exclude(
            tipo=ItemPedido.Tipo.INGRESSO, ingresso__situacao=Ingresso.Situacao.USADO).update(
            situacao=ItemPedido.Situacao.CANCELADO, atualizado_em=agora)
        _auditar(usuario, "financeiro.chargeback_perdido", cb.pedido, {"chargeback": cb.pk})


def destinatarios():
    ids = MembroEquipe.objects.filter(situacao=MembroEquipe.Situacao.ATIVO, usuario__is_active=True,
                                      perfis__overlap=[Perfil.ADMINISTRADOR, Perfil.FINANCEIRO]).values("usuario")
    return sorted(set(Usuario.objects.filter(pk__in=ids).values_list("email", flat=True))
                  | set(Usuario.objects.filter(is_superuser=True, is_active=True).values_list("email", flat=True)))


def avisar(chargeback_id):
    """E-mail interno para Administrador e Financeiro: nº do pedido, valor e o que foi bloqueado."""
    from django.urls import reverse

    cb = Chargeback.objects.select_related("pedido").get(pk=chargeback_id)
    para = destinatarios()
    if not para:
        return 0
    b = cb.bloqueados
    corpo = (f"Chargeback registrado no pedido #{cb.pedido.numero} em {exibir(cb.criado_em)}.\n"
             f"Valor contestado: {brl(cb.valor)}. Aviso do banco em {cb.avisado_em:%d/%m/%Y}.\n"
             f"Bloqueados: {len(b.get('ingressos', {}))} ingresso(s) e {len(b.get('cupons', {}))} cupom(ns) de kit.\n\n"
             f"Acompanhe e registre o resultado da contestação: {settings.SITE_URL}{reverse('financeiro:chargeback', args=[cb.pk])}\n")
    return send_mail(f"Chargeback no pedido #{cb.pedido.numero}", corpo, None, para)
