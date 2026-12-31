"""Serviços de referência do pagamento (HU-050, HU-053, HU-121).

Mostram, com o modelo de dados, a ordem das gravações e onde ficam as
transações. A aplicação real acrescenta assinatura HMAC, logs e a fila.
"""
import logging
import secrets
from datetime import timedelta

from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone

from cupons.models import Cupom, UsoCupom
from eventos.models import Sessao
from ingressos.models import EstoqueSessao
from kits.models import Kit
from pedidos.models import Ingresso, Pedido

from .models import AvisoPagamento, Cobranca

log = logging.getLogger(__name__)


class RecusaDaApi(Exception):
    """A Cobranca-API recusou a criação (4xx): não adianta repetir igual."""


class FalhaTemporaria(Exception):
    """Timeout ou 5xx: o resultado é desconhecido; repetir com o mesmo txid."""


def novo_txid():
    # Pix: txid de 26 a 35 caracteres alfanuméricos, definido por quem cria a cobrança.
    return secrets.token_hex(16)


def gerar_pix(pedido, api, agora, prazo_para_pagar=timedelta(minutes=15)):
    """Cria (ou retoma) a cobrança Pix do pedido. Devolve a Cobranca.

    1. Transação curta: reaproveita a cobrança ``criando`` do pedido, se houver,
       ou grava uma nova com txid próprio. Commit ANTES de chamar a API.
    2. Chama a API com o txid (PUT /cob/{txid}: idempotente).
    3. Sucesso: na mesma transação, cobrança ``criada`` e pedido
       reservado → aguardando. Se a reserva venceu nesse meio-tempo, a cobrança
       é cancelada (e cancelada na API).
    """
    def chamar(cobranca):
        resposta = api.criar_pix(txid=cobranca.id_externo, valor=cobranca.valor_cobrado, expira_em=cobranca.expira_em)
        return {"pix_copia_e_cola": resposta["copia_e_cola"]}

    return _gerar(pedido, api, agora, prazo_para_pagar, {"meio": "pix", "valor_cobrado": pedido.total}, chamar)


def gerar_cartao(pedido, api, agora, parcelas, acrescimo, retorno, prazo_para_pagar=timedelta(minutes=15), descricao=""):
    """Cria (ou retoma) o link do C6 para o cartão (HU-054), na mesma ordem do Pix.

    A referência (``id_externo``) nasce aqui e vai como ``Idempotency-Key``: repetir
    depois de timeout devolve o mesmo link. O valor do link é o pedido mais o
    acréscimo das parcelas escolhidas; o id do link no banco fica em ``id_link``,
    que é o que chega no aviso ``checkout.*``.
    """
    def chamar(cobranca):
        resposta = api.criar_link(referencia=cobranca.id_externo, valor=cobranca.valor_cobrado, parcelas=cobranca.parcelas,
                                  expira_em=cobranca.expira_em, retorno=retorno, descricao=descricao)
        return {"id_link": resposta["id"], "link_pagamento": resposta["url"]}

    dados = {"meio": "cartao", "parcelas": parcelas, "acrescimo": acrescimo, "valor_cobrado": pedido.total + acrescimo}
    return _gerar(pedido, api, agora, prazo_para_pagar, dados, chamar)


def _cancelar_na_api(api, cobranca):
    if cobranca.meio == "pix_auto":
        from . import pix_automatico

        pix_automatico.cancelar_na_api(api, cobranca)
    elif cobranca.meio == "cartao":
        if cobranca.id_link:
            api.cancelar_link(cobranca.id_link)
    else:
        api.cancelar(cobranca.id_externo)


def _gerar(pedido, api, agora, prazo_para_pagar, dados, chamar):
    with transaction.atomic():
        # Trava o pedido e relê o total: um cupom mudado ao mesmo tempo não fica fora da cobrança.
        total = Pedido.objects.select_for_update().values_list("total", flat=True).get(pk=pedido.pk)
        if total != pedido.total and dados["meio"] in ("pix", "cartao"):  # Pix Automático cobra a parcela
            dados = {**dados, "valor_cobrado": dados["valor_cobrado"] - pedido.total + total}
            pedido.total = total
        aberta = Cobranca.objects.select_for_update().filter(pedido=pedido, situacao__in=["criando", "criada"]).first()
        if aberta is not None and aberta.situacao == "criada":
            return aberta  # QR ou link já gerado (clique repetido): devolve o mesmo
        mesma = aberta is not None and aberta.meio == dados["meio"] and aberta.parcelas == dados.get("parcelas", 1)
        if aberta is not None and not mesma:
            # Outro meio ou outras parcelas depois de um timeout: a tentativa anterior é descartada.
            Cobranca.objects.filter(pk=aberta.pk).update(situacao="cancelada", erro="trocou o meio ou as parcelas")
            transaction.on_commit(lambda c=aberta: _cancelar_na_api(api, c))
            aberta = None
        cobranca = aberta
        if cobranca is None:
            try:
                with transaction.atomic():
                    cobranca = Cobranca.objects.create(
                        pedido=pedido, valor=pedido.total, id_externo=novo_txid(), expira_em=agora + prazo_para_pagar, **dados,
                    )
            except IntegrityError:
                # Outra aba criou ao mesmo tempo (único parcial): usa a dela.
                cobranca = Cobranca.objects.get(pedido=pedido, situacao__in=["criando", "criada"])
                if cobranca.situacao == "criada":
                    return cobranca
        Cobranca.objects.filter(pk=cobranca.pk).update(tentativas=F("tentativas") + 1)

    try:
        campos = chamar(cobranca)
    except RecusaDaApi as erro:
        Cobranca.objects.filter(pk=cobranca.pk, situacao="criando").update(situacao="falhou", erro=str(erro))
        raise
    except FalhaTemporaria as erro:
        Cobranca.objects.filter(pk=cobranca.pk, situacao="criando").update(erro=str(erro))
        raise

    with transaction.atomic():
        if Pedido.objects.iniciar_pagamento(pedido.pk, cobranca.expira_em, agora):
            Cobranca.objects.filter(pk=cobranca.pk).update(situacao="criada", **campos)
            transaction.on_commit(lambda: _avisar("avisar_aguardando", pedido.pk))
        else:
            Cobranca.objects.filter(pk=cobranca.pk).update(situacao="cancelada", erro="reserva vencida antes do QR", **campos)
            cobranca.refresh_from_db()
            transaction.on_commit(lambda: _cancelar_na_api(api, cobranca))
    cobranca.refresh_from_db()
    return cobranca


def processar_aviso(chave_evento, txid, valor_pago, payload, agora):
    """Processa um aviso de pagamento já autenticado. Devolve o resultado gravado.

    Tudo numa transação: o AvisoPagamento, a transição do pedido e os efeitos.
    Falha = rollback de tudo (a API reenvia). Chave repetida = devolve o
    resultado anterior, sem mudar nada.
    """
    anterior = AvisoPagamento.objects.filter(chave_evento=chave_evento).values_list("resultado", flat=True).first()
    if anterior:
        return anterior
    try:
        with transaction.atomic():
            cobranca = Cobranca.objects.get(id_externo=txid)
            aviso = AvisoPagamento.objects.create(
                chave_evento=chave_evento, tipo=cobranca.meio, cobranca=cobranca, payload=payload,
                assinatura_valida=True, processado_em=agora,
            )
            pedido_id = cobranca.pedido_id
            if valor_pago != cobranca.valor_cobrado:
                resultado = AvisoPagamento.Resultado.DIVERGENTE
            elif Pedido.objects.confirmar_pagamento(pedido_id, agora):
                Cobranca.objects.filter(pk=cobranca.pk).update(situacao="paga", pago_em=agora, valor_pago=valor_pago)
                if cobranca.meio == "pix_auto":
                    # 1ª parcela paga: recorrência ativa e as próximas parcelas agendadas (HU-184).
                    from . import pix_automatico

                    pix_automatico.ativar(cobranca.pk)
                _efeitos_da_confirmacao(pedido_id)
                # transaction.on_commit(lambda: fila.enfileirar_emissao(pedido_id))
                resultado = AvisoPagamento.Resultado.PROCESSADO
            elif cobranca.pago_em is None and Pedido.objects.registrar_pago_apos_expirar(pedido_id):
                Cobranca.objects.filter(pk=cobranca.pk).update(pago_em=agora, valor_pago=valor_pago)
                resultado = AvisoPagamento.Resultado.APOS_EXPIRAR
                # Pago depois do prazo: tenta refazer a reserva e concluir; sem lugar, devolve o valor.
                transaction.on_commit(lambda: _resolver_depois(pedido_id))
            else:
                # Pedido já confirmado ou já na fila financeira por outro aviso.
                resultado = AvisoPagamento.Resultado.DUPLICADO
            AvisoPagamento.objects.filter(pk=aviso.pk).update(resultado=resultado)
            return resultado
    except IntegrityError:
        # Outro processo gravou o mesmo aviso ao mesmo tempo: vale o resultado dele.
        anterior = AvisoPagamento.objects.filter(chave_evento=chave_evento).values_list("resultado", flat=True).first()
        if anterior is None:
            raise
        return anterior


class SemLugarDeNovo(Exception):
    """Pagamento depois do prazo: algum lugar, ingresso, kit ou cupom do pedido não está mais disponível."""


def _reservar_de_novo(pedido, agora):
    """Refaz a reserva do pedido expirado com as mesmas condições (lugar, tipo, kit e cupom), ou levanta."""
    from collections import Counter

    itens = list(pedido.itens.filter(situacao="ativo").select_related("sessao", "tipo_ingresso", "kit"))
    if not itens:
        raise SemLugarDeNovo("O pedido não tem itens para refazer.")
    por_sessao = Counter(i.sessao_id for i in itens if i.tipo == "ingresso")
    for sessao_id in sorted(por_sessao):
        sessao = next(i.sessao for i in itens if i.sessao_id == sessao_id)
        if sessao.inicio <= agora:
            raise SemLugarDeNovo("A sessão já começou.")
        if not Sessao.objects.reservar_lugares(sessao_id, por_sessao[sessao_id]):
            raise SemLugarDeNovo("Os lugares da sessão acabaram.")
    estoque = {}
    for i in itens:
        if i.tipo == "ingresso":
            n, meias, tipo = estoque.get((i.sessao_id, i.tipo_ingresso_id), (0, 0, i.tipo_ingresso))
            estoque[(i.sessao_id, i.tipo_ingresso_id)] = (n + 1, meias + int(i.conta_no_maximo_meias), tipo)
    for (sessao_id, _), (n, meias, tipo) in sorted(estoque.items()):
        if not EstoqueSessao.objects.reservar(tipo, sessao_id, n, meias):
            raise SemLugarDeNovo("Este tipo de ingresso esgotou na sessão.")
    for kit_id, n in Counter(i.kit_id for i in itens if i.tipo == "kit").items():
        if not Kit.objects.filter(pk=kit_id, ocupados__lte=F("quantidade_disponivel") - n).update(ocupados=F("ocupados") + n):
            raise SemLugarDeNovo("Os kits esgotaram.")
    # Os usos de cupom voltaram ao cupom na expiração: reserva de novo (desconto por pedido conta 1 vez).
    usos = list(UsoCupom.objects.filter(pedido=pedido, situacao="devolvido").select_related("cupom"))
    por_pedido = set()
    for uso in usos:
        if uso.cupom.tipo_desconto == "valor_pedido":
            if uso.cupom_id in por_pedido:
                continue
            por_pedido.add(uso.cupom_id)
        if not Cupom.objects.reservar_uso(uso.cupom_id):
            raise SemLugarDeNovo("O cupom usado no pedido não tem mais usos.")
    UsoCupom.objects.filter(pk__in=[u.pk for u in usos]).update(situacao="reservado", devolvido_em=None)


def resolver_pago_apos_expirar(pedido_id, agora=None, api=None):
    """Pagamento que chegou depois do prazo do Pix.

    Se ainda há lugar para todo o pedido, refaz a reserva e conclui a venda (ingressos e cupons
    saem como numa compra normal). Se não há, devolve o valor pago e avisa o comprador.
    Devolve "confirmado", "devolvido" ou None (pedido não está mais nessa situação).
    """
    from contas.equipe import auditar
    from financeiro import reembolsos

    agora = agora or timezone.now()
    with transaction.atomic():
        pedido = Pedido.objects.select_for_update().filter(pk=pedido_id, situacao=Pedido.Situacao.PAGO_APOS_EXPIRAR).first()
        if pedido is None:
            return None
        cobranca = Cobranca.objects.filter(pedido=pedido, pago_em__isnull=False).order_by("-pago_em", "-pk").first()
        try:
            with transaction.atomic():
                _reservar_de_novo(pedido, agora)
                Pedido.objects.filter(pk=pedido.pk).update(situacao=Pedido.Situacao.CONFIRMADO, confirmado_em=agora)
                if cobranca:
                    Cobranca.objects.filter(pk=cobranca.pk).update(situacao=Cobranca.Situacao.PAGA)
                _efeitos_da_confirmacao(pedido.pk)
            resultado, motivo = "confirmado", ""
        except SemLugarDeNovo as erro:
            motivo = str(erro)
            if cobranca:
                Cobranca.objects.filter(pk=cobranca.pk).update(situacao=Cobranca.Situacao.PAGA)
            reembolsos.pago_sem_lugar(Pedido.objects.get(pk=pedido.pk), motivo, agora, api)
            resultado = "devolvido"
        auditar(None, "pedido.pago_apos_expirar", "pedido", pedido.pk, depois={"resultado": resultado, "motivo": motivo})
    return resultado


def _resolver_depois(pedido_id):
    try:
        resolver_pago_apos_expirar(pedido_id)
    except Exception:  # noqa: BLE001 — a varredura periódica tenta de novo
        log.exception("pago_apos_expirar_falhou pedido=%s", pedido_id)


def resolver_pendentes(agora=None):
    """Varredura: pedidos pagos depois do prazo que ainda não foram resolvidos (worker reiniciado, erro)."""
    ids = list(Pedido.objects.filter(situacao=Pedido.Situacao.PAGO_APOS_EXPIRAR).values_list("pk", flat=True)[:100])
    for pk in ids:
        _resolver_depois(pk)
    return len(ids)


def _efeitos_da_confirmacao(pedido_id):
    """Na mesma transação da confirmação: usos de cupom confirmados e um Ingresso
    ``emitindo`` por item (HU-120, HU-121). A emissão (QR e e-mail) segue depois."""
    from pedidos import emissao

    UsoCupom.objects.filter(pedido_id=pedido_id, situacao="reservado").update(situacao="confirmado")
    for item in Pedido.objects.get(pk=pedido_id).itens.filter(tipo="ingresso").select_related("tipo_entrada"):
        Ingresso.objects.create(
            item=item, sessao_id=item.sessao_id, participante_nome=item.participante_nome,
            participante_email=item.participante_email, eh_meia=item.tipo_entrada.eh_meia_entrada,
            **emissao.dados_novo_ingresso(),
        )
    # Pedido de kit: 1 cupom por item do kit, na mesma transação (HU-164); o e-mail vai depois do commit.
    from kits import servicos as kits

    itens_kit = list(Pedido.objects.get(pk=pedido_id).itens.filter(tipo="kit"))
    for item in itens_kit:
        kits.gerar_cupons(item)
    if itens_kit:
        transaction.on_commit(lambda: kits.enviar_cupons(pedido_id))
    emissao.agendar(pedido_id)


def confirmar_gratuito(pedido_id, agora):
    """Pedido de R$ 0,00 com a reserva vigente: confirma sem meio de pagamento (HU-120).

    O total é o gravado na reserva, já com os usos de cupom reservados. Repetir
    devolve True sem criar nada de novo (o pedido já está confirmado).
    """
    with transaction.atomic():
        if Pedido.objects.confirmar_gratuito(pedido_id, agora):
            _efeitos_da_confirmacao(pedido_id)
            return True
    return Pedido.objects.filter(pk=pedido_id, situacao="confirmado", total=0).exists()


def _liberar(pedido_id):
    """Devolve lugares, estoque do ingresso, kits e usos de cupom do pedido."""
    pedido = Pedido.objects.get(pk=pedido_id)
    for item in pedido.itens.filter(tipo="ingresso"):
        Sessao.objects.liberar_lugares(item.sessao_id, 1)
        EstoqueSessao.objects.liberar(item.tipo_ingresso_id, item.sessao_id, 1, int(item.conta_no_maximo_meias))
    for item in pedido.itens.filter(tipo="kit"):
        Kit.objects.filter(pk=item.kit_id, ocupados__gte=1).update(ocupados=F("ocupados") - 1)
    from cupons.servicos import devolver_usos

    devolver_usos(list(UsoCupom.objects.filter(pedido_id=pedido_id, situacao="reservado")))


def expirar_pedido(pedido_id, agora, api=None):
    """Worker: expira o pedido se o prazo gravado venceu e ninguém confirmou antes.

    Só devolve lugares e usos de cupom se a transição venceu (1 linha).
    """
    with transaction.atomic():
        if not Pedido.objects.expirar(pedido_id, agora):
            return False
        _liberar(pedido_id)
        if Cobranca.objects.filter(pedido_id=pedido_id, meio__in=["pix", "pix_auto"], situacao="criada").exists():
            transaction.on_commit(lambda: _avisar("avisar_pix_expirado", pedido_id))
        _cancelar_cobrancas(pedido_id, "expirada", api)
        return True


def _avisar(nome, pedido_id):
    """E-mail do pagamento (HU-173) depois do commit; um erro aqui nunca desfaz o pagamento."""
    from comunicacao import lembretes

    try:
        getattr(lembretes, nome)(pedido_id)
    except Exception:  # noqa: BLE001
        log.exception("aviso_pagamento_falhou %s pedido=%s", nome, pedido_id)


def desistir(pedido_id, api=None):
    """O comprador volta ao carrinho antes de pagar: reservado → cancelado, com tudo devolvido."""
    with transaction.atomic():
        if Pedido.objects.filter(pk=pedido_id, situacao="reservado").update(situacao="cancelado") != 1:
            return False
        _liberar(pedido_id)
        _cancelar_cobrancas(pedido_id, "cancelada", api)
        return True


def cancelar_pedido_aberto(pedido_id, api=None):
    """Evento cancelado (HU-018): reserva ou pedido aguardando pagamento vira cancelado, com tudo devolvido."""
    with transaction.atomic():
        if Pedido.objects.filter(pk=pedido_id, situacao__in=["reservado", "aguardando"]).update(situacao="cancelado") != 1:
            return False
        _liberar(pedido_id)
        _cancelar_cobrancas(pedido_id, "cancelada", api)
        return True


def _cancelar_cobrancas(pedido_id, situacao, api):
    """Pix removido ou link do cartão cancelado na API depois do commit (HU-054: o link vale 7 dias no banco)."""
    abertas = list(Cobranca.objects.filter(pedido_id=pedido_id, situacao__in=["criando", "criada"]))
    Cobranca.objects.filter(pedido_id=pedido_id, situacao__in=["criando", "criada"]).update(situacao=situacao)
    if any(c.meio == "pix_auto" for c in abertas):
        from . import pix_automatico

        pix_automatico.marcar_canceladas([c.pk for c in abertas])
    if api is not None:
        for cobranca in abertas:
            transaction.on_commit(lambda c=cobranca: _cancelar_na_api(api, c))
