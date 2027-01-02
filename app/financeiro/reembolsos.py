"""Cancelamento pelo comprador e gestão de reembolsos (HU-063, HU-082).

Regras:

- Dentro do arrependimento (``prazo_arrependimento_dias`` congelado no pedido na compra, 7 dias do
  CDC art. 49, contados da confirmação) e até ``cancelamento_ate_horas_antes`` da
  sessão: o reembolso é aprovado na hora. Fora disso, fica "Solicitado" e a
  equipe (Administrador ou Financeiro) aprova ou recusa com motivo.
- Volta o valor pago do ingresso, sem taxa (não há taxa de conveniência).
- Aprovado: o ingresso é cancelado e o lugar volta à venda. O uso do cupom volta
  só se a venda de ingressos do evento ainda estiver aberta.
- Kit: só o kit inteiro e só sem nenhum uso dos cupons; os cupons são cancelados.
- Pix: devolução pela Cobranca-API, com o id da devolução gravado antes da
  chamada (repetir não devolve duas vezes). Cartão: a API não estorna; fica
  "Fazer no banco" e a equipe conclui com o comprovante.
"""
import logging
from dataclasses import dataclass, field
from datetime import timedelta
from decimal import Decimal

from django.db import connection, transaction
from django.db.models import F, Q, Sum
from django.utils import timezone

from contas.equipe import auditar
from cupons.models import Cupom, UsoCupom
from eventos.models import Sessao
from ingressos.models import EstoqueSessao
from kits.models import Kit
from pagamentos.models import Cobranca
from pagamentos.servicos import FalhaTemporaria, RecusaDaApi
from pedidos.models import Ingresso, ItemPedido, Pedido

from .models import ItemReembolso, Reembolso

log = logging.getLogger(__name__)

S = Reembolso.Situacao
ABERTOS = [S.SOLICITADO, S.APROVADO, S.EM_PROCESSAMENTO, S.FAZER_NO_BANCO]
PENDENTES = [S.SOLICITADO, S.EM_PROCESSAMENTO, S.FALHOU]
REEMBOLSAVEIS = [Pedido.Situacao.CONFIRMADO, Pedido.Situacao.PARCIALMENTE_REEMBOLSADO]


class ReembolsoRecusado(Exception):
    """Pedido de cancelamento que não pode seguir; a mensagem vai para a tela."""


def regras(pedido):
    """Arrependimento e cancelamento congelados no pedido na compra (B7)."""
    from configuracoes.regras import do_pedido

    return do_pedido(pedido)


def brl(valor):
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _dmh(momento):
    return timezone.localtime(momento).strftime("%d/%m/%Y %H:%M")


def prazo_cdc(pedido, r=None):
    """Fim do arrependimento: confirmação + 7 dias (ou o prazo maior das regras da compra)."""
    base = pedido.confirmado_em or pedido.criado_em
    return base + timedelta(days=(r or regras(pedido)).prazo_arrependimento_dias)


def meio(pedido):
    cobranca = _cobranca_paga(pedido)
    return cobranca.meio if cobranca else (pedido.meio_pagamento or "")


def _cobranca_paga(pedido):
    return Cobranca.objects.filter(pedido=pedido, situacao=Cobranca.Situacao.PAGA).order_by("-pk").first()


def kit_usado(item):
    """Algum cupom do kit vendido já foi usado (reservado ou confirmado)?

    Dentro de uma transação, trava os cupons do kit: um uso no checkout ao mesmo tempo espera o reembolso
    (que cancela os cupons) ou é visto aqui.
    """
    if connection.in_atomic_block:
        list(Cupom.objects.select_for_update().filter(kit_vendido=item).values_list("pk", flat=True))
    return UsoCupom.objects.filter(cupom__kit_vendido=item).exclude(situacao=UsoCupom.Situacao.DEVOLVIDO).exists()


def _em_reembolso(pedido):
    return set(ItemReembolso.objects.filter(item__pedido=pedido, reembolso__situacao__in=ABERTOS).values_list("item_id", flat=True))


@dataclass
class Opcao:
    item: ItemPedido
    pode: bool
    motivo: str = ""  # por que não dá para cancelar


def opcoes(pedido, agora):
    """Itens do pedido com o que dá para cancelar (tela do comprador e reembolso manual)."""
    abertos = _em_reembolso(pedido)
    itens = pedido.itens.filter(situacao=ItemPedido.Situacao.ATIVO).select_related(
        "sessao__evento_local__evento", "sessao__evento_local__local", "tipo_entrada", "kit", "ingresso").order_by("pk")
    saida = []
    for item in itens:
        if item.pk in abertos:
            saida.append(Opcao(item, False, "Cancelamento já pedido"))
        elif item.tipo == ItemPedido.Tipo.KIT:
            saida.append(Opcao(item, False, "Algum cupom do kit já foi usado") if kit_usado(item) else Opcao(item, True))
        else:
            ingresso = getattr(item, "ingresso", None)
            if ingresso and ingresso.situacao == Ingresso.Situacao.USADO:
                saida.append(Opcao(item, False, "Ingresso já usado na portaria"))
            elif item.sessao.inicio <= agora:
                saida.append(Opcao(item, False, "A sessão já aconteceu"))
            else:
                saida.append(Opcao(item, True))
    return saida


@dataclass
class Avaliacao:
    automatico: bool
    dentro_do_arrependimento: bool
    prazo: object
    explicacao: str
    valor: Decimal = Decimal("0")
    itens: list = field(default_factory=list)
    origem: str = Reembolso.Origem.COMPRADOR


def avaliar(pedido, itens, agora, r=None):
    """Automático ou em análise, com a explicação que o comprador lê antes de confirmar."""
    r = r or regras(pedido)
    prazo = prazo_cdc(pedido, r)
    dentro = agora <= prazo
    horas = timedelta(hours=r.cancelamento_ate_horas_antes)
    sessoes = [i.sessao for i in itens if i.tipo == ItemPedido.Tipo.INGRESSO]
    em_cima = [s for s in sessoes if s.inicio - agora < horas]
    valor = _teto(pedido, sum((i.valor_final for i in itens), Decimal("0")))
    adiamento = _adiamento(itens, agora)
    if adiamento:
        texto = (f"O evento foi adiado e o reembolso integral vale até {adiamento.prazo_reembolso_ate.strftime('%d/%m/%Y')}: "
                 f"o cancelamento é feito na hora e você recebe {brl(valor)} de volta.")
        return Avaliacao(True, dentro, prazo, texto, valor, list(itens), Reembolso.Origem.ADIAMENTO)
    if dentro and not em_cima:
        texto = (f"Você está dentro do prazo de arrependimento (até {_dmh(prazo)}): o cancelamento é feito na hora "
                 f"e você recebe {brl(valor)} de volta.")
        return Avaliacao(True, True, prazo, texto, valor, list(itens))
    if not dentro:
        texto = (f"O prazo de arrependimento terminou em {_dmh(prazo)}. O pedido vai para a análise da produtora, "
                 "que responde por e-mail.")
    else:
        texto = (f"Faltam menos de {r.cancelamento_ate_horas_antes} horas para a sessão. O pedido vai para a análise "
                 "da produtora, que responde por e-mail.")
    return Avaliacao(False, dentro, prazo, texto, valor, list(itens))


def _adiamento(itens, agora):
    """Adiamento (HU-017) com prazo de reembolso aberto para as sessões dos itens; kit: qualquer sessão do evento."""
    from eventos.models import Sessao
    from eventos.situacao import adiamento_vigente

    ids = {i.sessao_id for i in itens if i.tipo == ItemPedido.Tipo.INGRESSO}
    eventos = {i.kit.evento_id for i in itens if i.tipo == ItemPedido.Tipo.KIT}
    if eventos:
        ids |= set(Sessao.objects.filter(evento_local__evento_id__in=eventos).values_list("pk", flat=True))
    return adiamento_vigente(ids, agora) if ids else None


def _selecionar(pedido, ids, agora):
    disponiveis = {o.item.pk: o for o in opcoes(pedido, agora)}
    if pedido.tipo == Pedido.Tipo.KITS:
        # Kit: sempre o kit inteiro (HU-082).
        ids = list(disponiveis)
    escolhidos = []
    for pk in ids:
        o = disponiveis.get(int(pk)) if str(pk).isdecimal() else None
        if o is None:
            raise ReembolsoRecusado("Esse item não está mais neste pedido.")
        if not o.pode:
            raise ReembolsoRecusado(o.motivo + ".")
        escolhidos.append(o.item)
    if not escolhidos:
        raise ReembolsoRecusado("Escolha pelo menos um ingresso para cancelar.")
    return escolhidos


def _teto(pedido, valor):
    """Kit no Pix Automático (HU-184): devolve no máximo o que já foi pago (1ª parcela + parcelas pagas)."""
    from pagamentos import pix_automatico

    pago = pix_automatico.valor_pago(pedido)
    return valor if pago is None else min(valor, pago)


def previa(pedido, ids, agora):
    """Prévia do reembolso manual (3.4ª revisão de UX): itens escolhidos, quanto volta e quanto resta no pedido.
    Mesmas regras do registro (levanta ReembolsoRecusado); nada é gravado."""
    itens = _selecionar(pedido, ids, agora)
    soma = sum((i.valor_final for i in itens), Decimal("0"))
    ativos = sum(pedido.itens.filter(situacao=ItemPedido.Situacao.ATIVO).values_list("valor_final", flat=True), Decimal("0"))
    cobranca = _cobranca_paga(pedido)
    return {"itens": itens, "valor": _teto(pedido, soma), "restam": ativos - soma, "n": len(itens),
            "kit": pedido.tipo == Pedido.Tipo.KITS, "meio": meio(pedido),
            "acrescimo": bool(cobranca and cobranca.meio == "cartao" and (cobranca.acrescimo or 0) > 0)}


def _criar(pedido, itens, origem, usuario, motivo, dentro):
    ativos = pedido.itens.filter(situacao=ItemPedido.Situacao.ATIVO).count()
    reembolso = Reembolso.objects.create(
        pedido=pedido, origem=origem, total=len(itens) == ativos, valor=_teto(pedido, sum((i.valor_final for i in itens), Decimal("0"))),
        dentro_do_arrependimento=dentro, solicitado_por=usuario, motivo=(motivo or "").strip()[:1000],
    )
    ItemReembolso.objects.bulk_create([ItemReembolso(reembolso=reembolso, item=i, valor=i.valor_final) for i in itens])
    return reembolso


def solicitar(pedido, ids, usuario, motivo, agora, api=None):
    """Comprador pede o cancelamento (HU-063). Volta o reembolso criado."""
    with transaction.atomic():
        pedido = Pedido.objects.select_for_update().get(pk=pedido.pk)
        if pedido.situacao not in REEMBOLSAVEIS:
            raise ReembolsoRecusado("Este pedido não pode mais ser cancelado.")
        itens = _selecionar(pedido, ids, agora)
        av = avaliar(pedido, itens, agora)
        reembolso = _criar(pedido, itens, av.origem, usuario, motivo, av.dentro_do_arrependimento)
        auditar(usuario, "reembolso.solicitar", "reembolso", reembolso.pk,
                depois={"pedido": pedido.numero, "valor": str(reembolso.valor), "automatico": av.automatico})
        if av.automatico:
            _efetivar(reembolso, None, agora, api)
        else:
            _avisar_depois(reembolso.pk, "solicitado")
    return reembolso


def manual(pedido, ids, usuario, motivo, agora, api=None):
    """Reembolso feito pela equipe (HU-082): aprovado na hora."""
    if not (motivo or "").strip():
        raise ReembolsoRecusado("Informe o motivo do reembolso.")
    with transaction.atomic():
        pedido = Pedido.objects.select_for_update().get(pk=pedido.pk)
        if pedido.situacao not in REEMBOLSAVEIS:
            raise ReembolsoRecusado("Só pedidos pagos podem ser reembolsados.")
        itens = _selecionar(pedido, ids, agora)
        reembolso = _criar(pedido, itens, Reembolso.Origem.MANUAL, usuario, motivo, agora <= prazo_cdc(pedido))
        auditar(usuario, "reembolso.manual", "reembolso", reembolso.pk,
                depois={"pedido": pedido.numero, "valor": str(reembolso.valor), "motivo": reembolso.motivo})
        _efetivar(reembolso, usuario, agora, api)
    return reembolso


def por_evento(pedido, itens, usuario, motivo, agora, api=None):
    """Evento cancelado (HU-018): reembolso integral só dos itens deste evento, aprovado na hora."""
    with transaction.atomic():
        pedido = Pedido.objects.select_for_update().get(pk=pedido.pk)
        if pedido.situacao not in REEMBOLSAVEIS:
            raise ReembolsoRecusado("Pedido sem pagamento a devolver.")
        ids = [i.pk for i in itens]
        itens = list(pedido.itens.filter(pk__in=ids, situacao=ItemPedido.Situacao.ATIVO)
                     .exclude(reembolsos__reembolso__situacao__in=ABERTOS))
        if not itens:
            raise ReembolsoRecusado("Os itens deste evento já foram reembolsados.")
        reembolso = _criar(pedido, itens, Reembolso.Origem.CANCELAMENTO_EVENTO, usuario, motivo, agora <= prazo_cdc(pedido))
        auditar(usuario, "reembolso.cancelamento_evento", "reembolso", reembolso.pk,
                depois={"pedido": pedido.numero, "valor": str(reembolso.valor)})
        _efetivar(reembolso, usuario, agora, api)
    return reembolso


def pago_sem_lugar(pedido, motivo, agora, api=None):
    """Pagamento depois do prazo sem lugar para refazer a compra: devolve todo o valor pago, sem análise.

    Os lugares e os usos de cupom já voltaram à venda na expiração: só os itens são marcados como reembolsados.
    O comprador vê o motivo num alerta na tela do pedido (``sem_lugar``); o e-mail é só o do reembolso concluído.
    """
    cobranca = Cobranca.objects.filter(pedido=pedido, pago_em__isnull=False).order_by("-pago_em", "-pk").first()
    itens = list(pedido.itens.filter(situacao=ItemPedido.Situacao.ATIVO))
    valor = (cobranca.valor_pago if cobranca and cobranca.valor_pago is not None else pedido.total) or Decimal("0")
    r = Reembolso.objects.create(pedido=pedido, origem=Reembolso.Origem.PAGO_APOS_EXPIRAR, total=True, valor=valor,
                                 motivo=motivo[:1000], decidido_em=agora)
    ItemReembolso.objects.bulk_create([ItemReembolso(reembolso=r, item=i, valor=i.valor_final) for i in itens])
    ItemPedido.objects.filter(pk__in=[i.pk for i in itens]).update(situacao=ItemPedido.Situacao.REEMBOLSADO, atualizado_em=agora)
    Pedido.objects.filter(pk=pedido.pk).update(situacao=Pedido.Situacao.REEMBOLSADO, atualizado_em=agora)
    if valor <= 0:
        r.situacao, r.concluido_em = S.CONCLUIDO, agora
    elif cobranca and cobranca.meio == "pix":
        r.situacao = S.EM_PROCESSAMENTO
    else:
        r.situacao = S.FAZER_NO_BANCO
    r.save(update_fields=["situacao", "concluido_em", "atualizado_em"])
    auditar(None, "reembolso.pago_sem_lugar", "reembolso", r.pk, depois={"pedido": pedido.numero, "valor": str(valor)})
    if r.situacao == S.EM_PROCESSAMENTO:
        transaction.on_commit(lambda: processar_pix(r.pk, api))
    return r


# Por que não deu para refazer a compra, no fim da frase "O pagamento foi recebido após o término da reserva e …".
_MOTIVO_CURTO = {
    "Os lugares da sessão acabaram.": "a sessão está esgotada",
    "A sessão já começou.": "a sessão já começou",
    "Este tipo de ingresso esgotou na sessão.": "este tipo de ingresso esgotou",
    "O cupom usado no pedido não tem mais usos.": "o cupom usado não tem mais usos",
    "Os kits esgotaram.": "o kit solicitado está indisponível",
}


def sem_lugar(pedido):
    """Popup da tela do pedido: o pagamento chegou depois do prazo e não havia mais lugar (valor devolvido).

    ``estado`` da devolução: concluido (verde), processando (azul) ou banco (cartão, feita pela produtora, azul).
    Ingressos: ``cabem`` dos ``pedidos`` ainda têm lugar hoje e voltam ao carrinho no botão.
    """
    from django.urls import reverse

    r = Reembolso.objects.filter(pedido=pedido, origem=Reembolso.Origem.PAGO_APOS_EXPIRAR).order_by("-pk").first()
    if r is None:
        return None
    via = {"pix": "via Pix", "cartao": "no cartão"}.get(meio(pedido), "pelo mesmo meio de pagamento")
    estado = {S.CONCLUIDO: "concluido", S.FAZER_NO_BANCO: "banco"}.get(r.situacao, "processando")
    devolucao = {"concluido": f"{brl(r.valor)} devolvidos {via}",
                 "processando": f"{brl(r.valor)} em devolução {via}",
                 "banco": f"{brl(r.valor)} serão devolvidos {via} pela produtora"}[estado]
    saida = {"valor": brl(r.valor), "estado": estado, "devolucao": devolucao, "kit": pedido.tipo == Pedido.Tipo.KITS,
             "motivo_curto": _MOTIVO_CURTO.get(r.motivo, "não há mais lugar")}
    if saida["kit"]:
        item = pedido.itens.filter(tipo="kit").select_related("kit__evento").first()
        saida["voltar"] = reverse("pagina_kits", args=[item.kit.evento.slug]) if item else reverse("inicio")
        saida["motivo_curto"] = "o kit solicitado está indisponível"
    else:
        from pedidos.compra import cabem_agora

        saida["pedidos"] = pedido.itens.filter(tipo="ingresso").count()
        saida["cabem"] = len(cabem_agora(pedido))
    return saida


def _travar(reembolso_id, situacoes):
    r = Reembolso.objects.select_for_update().select_related("pedido").filter(pk=reembolso_id, situacao__in=situacoes).first()
    if r is None:
        raise ReembolsoRecusado("Este reembolso mudou de situação. Atualize a página.")
    return r


def _sem_chargeback(r):
    if r.pedido.situacao == Pedido.Situacao.CHARGEBACK:
        raise ReembolsoRecusado("O pedido está em chargeback: o dinheiro volta pela contestação do cartão, não por reembolso.")


def aprovar(reembolso, usuario, agora, api=None):
    with transaction.atomic():
        r = _travar(reembolso.pk, [S.SOLICITADO])
        _sem_chargeback(r)
        for ir in r.itens.select_related("item"):
            if ir.item.situacao != ItemPedido.Situacao.ATIVO:
                raise ReembolsoRecusado("Um dos ingressos deste pedido já foi cancelado.")
            if ir.item.tipo == ItemPedido.Tipo.KIT and kit_usado(ir.item):
                raise ReembolsoRecusado("Um cupom do kit foi usado depois do pedido: o kit não pode mais ser reembolsado.")
        auditar(usuario, "reembolso.aprovar", "reembolso", r.pk, antes={"situacao": r.situacao})
        _efetivar(r, usuario, agora, api)
    return r


def recusar(reembolso, usuario, motivo, agora):
    motivo = (motivo or "").strip()
    if not motivo:
        raise ReembolsoRecusado("Escreva o motivo da recusa. Ele vai para o comprador.")
    with transaction.atomic():
        r = _travar(reembolso.pk, [S.SOLICITADO])
        r.situacao, r.motivo_recusa, r.decidido_por, r.decidido_em = S.RECUSADO, motivo[:1000], usuario, agora
        r.save(update_fields=["situacao", "motivo_recusa", "decidido_por", "decidido_em", "atualizado_em"])
        auditar(usuario, "reembolso.recusar", "reembolso", r.pk, antes={"situacao": S.SOLICITADO},
                depois={"situacao": S.RECUSADO, "motivo": r.motivo_recusa})
        _avisar_depois(r.pk, "recusado")
    return r


def concluir_no_banco(reembolso, usuario, comprovante, agora):
    """Cartão: a equipe fez o estorno no banco e anexa o comprovante."""
    if not comprovante:
        raise ReembolsoRecusado("Anexe o comprovante do estorno feito no banco.")
    with transaction.atomic():
        r = _travar(reembolso.pk, [S.FAZER_NO_BANCO])
        r.comprovante.save(f"reembolso-{r.pk}-{comprovante.name}"[-90:], comprovante, save=False)
        r.situacao, r.concluido_em, r.decidido_por = S.CONCLUIDO, agora, r.decidido_por or usuario
        r.save(update_fields=["comprovante", "situacao", "concluido_em", "decidido_por", "atualizado_em"])
        auditar(usuario, "reembolso.concluir", "reembolso", r.pk, antes={"situacao": S.FAZER_NO_BANCO},
                depois={"situacao": S.CONCLUIDO, "comprovante": r.comprovante.name})
        _avisar_depois(r.pk, "concluido")
    return r


def tentar_de_novo(reembolso, usuario, agora, api=None):
    """Pix que falhou: nova devolução, com um id novo."""
    with transaction.atomic():
        r = _travar(reembolso.pk, [S.FALHOU])
        _sem_chargeback(r)
        cobranca = _cobranca_paga(r.pedido)
        if cobranca is None or cobranca.meio != "pix":
            # Sem Pix pago para devolver pela API: a devolução é feita no banco, com comprovante.
            r.situacao, r.erro = S.FAZER_NO_BANCO, ""
            r.save(update_fields=["situacao", "erro", "atualizado_em"])
            auditar(usuario, "reembolso.tentar_de_novo", "reembolso", r.pk, antes={"situacao": S.FALHOU},
                    depois={"situacao": S.FAZER_NO_BANCO})
            return r
        r.situacao, r.erro, r.id_externo = S.EM_PROCESSAMENTO, "", ""
        r.save(update_fields=["situacao", "erro", "id_externo", "atualizado_em"])
        auditar(usuario, "reembolso.tentar_de_novo", "reembolso", r.pk, antes={"situacao": S.FALHOU})
        transaction.on_commit(lambda: processar_pix(r.pk, api))
    return r


# --- Efeitos da aprovação ---

def _venda_aberta(evento, agora):
    from kits.servicos import venda_ingressos_aberta

    return venda_ingressos_aberta(evento, agora)


def _cancelar_item(ir, agora):
    item = ir.item
    if ItemPedido.objects.filter(pk=item.pk, situacao=ItemPedido.Situacao.ATIVO).update(
            situacao=ItemPedido.Situacao.REEMBOLSADO, atualizado_em=agora) != 1:
        raise ReembolsoRecusado("Um dos ingressos deste pedido já foi cancelado.")
    if item.tipo == ItemPedido.Tipo.KIT:
        Kit.objects.filter(pk=item.kit_id, ocupados__gte=1).update(ocupados=F("ocupados") - 1)
        Cupom.objects.filter(kit_vendido=item).update(situacao=Cupom.Situacao.CANCELADO, atualizado_em=agora)
        return
    Ingresso.objects.filter(item=item).exclude(situacao=Ingresso.Situacao.USADO).update(
        situacao=Ingresso.Situacao.CANCELADO, cancelado_em=agora, atualizado_em=agora)
    Sessao.objects.liberar_lugares(item.sessao_id, 1)
    EstoqueSessao.objects.liberar(item.tipo_ingresso_id, item.sessao_id, 1, int(item.conta_no_maximo_meias))
    usos = list(UsoCupom.objects.filter(item=item).exclude(situacao=UsoCupom.Situacao.DEVOLVIDO))
    if usos and _venda_aberta(item.sessao.evento, agora):
        from cupons.servicos import devolver_usos

        devolver_usos(usos)
        ir.uso_cupom_devolvido = True
        ir.save(update_fields=["uso_cupom_devolvido"])


def _efetivar(r, usuario, agora, api):
    """Aprovado: cancela os itens, devolve lugares e cupons e começa a devolução do dinheiro."""
    for ir in r.itens.select_related("item__sessao__evento_local__evento"):
        _cancelar_item(ir, agora)
    pedido = r.pedido
    restam = pedido.itens.filter(situacao=ItemPedido.Situacao.ATIVO).exists()
    pedido.situacao = Pedido.Situacao.PARCIALMENTE_REEMBOLSADO if restam else Pedido.Situacao.REEMBOLSADO
    pedido.save(update_fields=["situacao", "atualizado_em"])
    if pedido.tipo == Pedido.Tipo.KITS and not restam:
        from pagamentos import pix_automatico
        from pagamentos.cobranca_api import obter_api

        pix_automatico.cancelar_do_pedido(pedido.pk, api or obter_api())
    r.decidido_por, r.decidido_em = usuario, agora
    cobranca = _cobranca_paga(pedido)
    if r.valor <= 0:
        r.situacao, r.concluido_em = S.CONCLUIDO, agora
    elif cobranca and cobranca.meio == "pix":
        r.situacao = S.EM_PROCESSAMENTO
    elif cobranca:
        r.situacao = S.FAZER_NO_BANCO
    else:
        r.situacao, r.erro = S.FAZER_NO_BANCO, "Pedido sem cobrança paga registrada: faça a devolução no banco."
    r.save(update_fields=["situacao", "decidido_por", "decidido_em", "concluido_em", "erro", "atualizado_em"])
    auditar(usuario, "reembolso.efetivar", "reembolso", r.pk,
            depois={"situacao": r.situacao, "pedido": pedido.situacao, "itens": [ir.item_id for ir in r.itens.all()]})
    if r.situacao == S.EM_PROCESSAMENTO:
        transaction.on_commit(lambda: processar_pix(r.pk, api))
    elif r.situacao == S.CONCLUIDO:
        _avisar_depois(r.pk, "concluido")


# --- Devolução do Pix ---

def _id_devolucao(r):
    # BACEN: até 35 caracteres alfanuméricos. Nova tentativa depois de falha = id novo.
    return f"GS{r.pedido.numero}R{r.pk}T{r.tentativas + 1}"[:35]


def processar_pix(reembolso_id, api=None):
    """Pede (ou consulta) a devolução do Pix. Roda depois do commit e no worker.

    O id da devolução é gravado antes da chamada: se a resposta se perder, a
    próxima volta consulta pelo mesmo id em vez de devolver de novo.
    """
    from pagamentos.cobranca_api import obter_api

    with transaction.atomic():
        r = Reembolso.objects.select_for_update().select_related("pedido").filter(pk=reembolso_id, situacao=S.EM_PROCESSAMENTO).first()
        if r is None:
            return None
        ja_pedido = bool(r.id_externo)
        if not ja_pedido:
            r.id_externo = _id_devolucao(r)
            r.tentativas += 1
            r.save(update_fields=["id_externo", "tentativas", "atualizado_em"])
    cobranca = _cobranca_paga(r.pedido)
    api = api or obter_api()
    try:
        if ja_pedido:
            status = api.consultar_devolucao(cobranca.id_externo, r.id_externo)["status"]
        else:
            status = api.devolver_pix(cobranca.id_externo, r.valor, r.id_externo)["status"]
    except FalhaTemporaria as erro:
        log.warning("devolucao_pix_adiada reembolso=%s erro=%s", r.pk, erro)
        Reembolso.objects.filter(pk=r.pk).update(erro=str(erro)[:2000])
        return S.EM_PROCESSAMENTO
    except RecusaDaApi as erro:
        return _registrar(r.pk, S.FALHOU, f"A Cobranca-API recusou a devolução: {erro}")
    if status == "DEVOLVIDO":
        return _registrar(r.pk, S.CONCLUIDO)
    if status == "NAO_REALIZADO":
        return _registrar(r.pk, S.FALHOU, "O banco não realizou a devolução do Pix.")
    return S.EM_PROCESSAMENTO


def _registrar(reembolso_id, situacao, erro=""):
    agora = timezone.now()
    with transaction.atomic():
        campos = {"situacao": situacao, "erro": erro[:2000], "atualizado_em": agora}
        if situacao == S.CONCLUIDO:
            campos["concluido_em"] = agora
        if Reembolso.objects.filter(pk=reembolso_id, situacao=S.EM_PROCESSAMENTO).update(**campos) != 1:
            return None
        auditar(None, "reembolso.pix", "reembolso", reembolso_id, depois={"situacao": situacao, "erro": erro[:300]})
        if situacao == S.CONCLUIDO:
            _avisar_depois(reembolso_id, "concluido")
    return situacao


def retomar_pix(api=None):
    """Worker: Pix em processamento parados há mais de 1 minuto."""
    limite = timezone.now() - timedelta(minutes=1)
    ids = list(Reembolso.objects.filter(situacao=S.EM_PROCESSAMENTO, atualizado_em__lt=limite).values_list("pk", flat=True)[:100])
    for pk in ids:
        try:
            processar_pix(pk, api)
        except Exception:  # noqa: BLE001 — um reembolso com problema não para os outros
            log.exception("retomar_pix_falhou reembolso=%s", pk)
    return len(ids)


# --- E-mails ---

MODELOS = {
    "solicitado": {
        "nome": "Reembolso em análise", "assunto": "Pedido #{pedido}: cancelamento em análise",
        "corpo": ("Olá, {nome}.\n\nRecebemos o seu pedido de cancelamento de {itens} do pedido #{pedido} ({valor}). "
                  "Ele está fora do prazo de cancelamento automático e vai para a análise da produtora. "
                  "Você recebe a resposta por e-mail.\n\nSeus ingressos seguem válidos até a decisão.\n"),
    },
    "recusado": {
        "nome": "Reembolso recusado", "assunto": "Pedido #{pedido}: cancelamento recusado",
        "corpo": ("Olá, {nome}.\n\nO pedido de cancelamento de {itens} do pedido #{pedido} foi recusado pela produtora.\n\n"
                  "Motivo: {motivo}\n\nSeus ingressos continuam válidos: {link}\n"),
    },
    "concluido": {
        "nome": "Reembolso concluído", "assunto": "Pedido #{pedido}: reembolso de {valor}",
        "corpo": ("Olá, {nome}.\n\nO reembolso de {valor} do pedido #{pedido} ({itens}) foi feito {como}.\n\n"
                  "Os ingressos cancelados não valem mais na portaria.\n"),
    },
}
CODIGOS = {"solicitado": "reembolso_solicitado", "recusado": "reembolso_recusado", "concluido": "reembolso_concluido"}


def _itens_txt(r):
    n = r.itens.count()
    if r.pedido.tipo == Pedido.Tipo.KITS:
        return "kit" if n == 1 else f"{n} kits"
    return "1 ingresso" if n == 1 else f"{n} ingressos"


def avisar(reembolso_id, tipo):
    from django.conf import settings
    from django.urls import reverse

    from comunicacao.models import ModeloEmail
    from kits.servicos import _enviar, _modelo

    r = Reembolso.objects.select_related("pedido__comprador").get(pk=reembolso_id)
    pedido, comprador = r.pedido, r.pedido.comprador
    como = {"pix": "no Pix que pagou o pedido", "cartao": "no cartão usado na compra (o prazo do extrato é o do seu banco)",
            "pix_auto": "na conta que pagou o Pix Automático"}
    valores = {"nome": comprador.nome, "pedido": pedido.numero, "valor": brl(r.valor), "itens": _itens_txt(r),
               "motivo": r.motivo_recusa, "como": como.get(meio(pedido), "pelo mesmo meio de pagamento"),
               "link": settings.SITE_URL + reverse("pedidos:meus_ingressos")}
    modelo = _modelo(ModeloEmail.Codigo(CODIGOS[tipo]), MODELOS[tipo])
    return _enviar(modelo, f"reembolso:{r.pk}:{tipo}", comprador.email, valores, None, pedido=pedido, usuario=comprador)


def _avisar_depois(reembolso_id, tipo):
    def _mandar():
        try:
            avisar(reembolso_id, tipo)
        except Exception:  # noqa: BLE001 — o e-mail fica no log de envios
            log.exception("aviso_reembolso_falhou reembolso=%s tipo=%s", reembolso_id, tipo)

    transaction.on_commit(_mandar)


# --- Painel (HU-082) ---

FILTROS = {
    "pendentes": ("Pendentes", Q(situacao__in=PENDENTES)),
    "banco": ("Fazer no banco", Q(situacao=S.FAZER_NO_BANCO)),
    "concluidos": ("Concluídos", Q(situacao=S.CONCLUIDO)),
    "recusados": ("Recusados", Q(situacao=S.RECUSADO)),
    "todos": ("Todos", Q()),
}


def fila(filtro, origem="", q="", evento=None):
    qs = Reembolso.objects.select_related("pedido__comprador", "solicitado_por", "decidido_por").prefetch_related(
        "itens__item__sessao__evento_local__evento", "itens__item__kit__evento", "itens__item__tipo_entrada",
        "pedido__cobrancas").order_by("-criado_em")
    qs = qs.filter(FILTROS.get(filtro, FILTROS["pendentes"])[1])
    if origem in Reembolso.Origem.values:
        qs = qs.filter(origem=origem)
    if evento:
        qs = qs.filter(Q(itens__item__sessao__evento_local__evento=evento) | Q(itens__item__kit__evento=evento)).distinct()
    q = (q or "").strip().lstrip("#")
    if q:
        filtro_q = Q(pedido__comprador__nome__icontains=q) | Q(pedido__comprador__email__icontains=q)
        if q.isdecimal():
            filtro_q |= Q(pedido__numero=int(q))
        qs = qs.filter(filtro_q)
    return qs


def contagens(base=None):
    """Quantos há em cada aba, no mesmo recorte da lista (eventos visíveis, evento, origem e busca)."""
    base = Reembolso.objects.all() if base is None else base
    return {chave: base.filter(cond).count() for chave, (_, cond) in FILTROS.items() if chave != "todos"}


def valor_pendente():
    return Reembolso.objects.filter(situacao__in=ABERTOS).aggregate(t=Sum("valor"))["t"] or Decimal("0")
