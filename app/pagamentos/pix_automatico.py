"""Pix Automático do BACEN no kit (HU-184).

- Só na venda de kits, só no C6 (o único banco validado na Cobranca-API) e com o CPF
  do comprador (o devedor da recorrência).
- Jornada 3: a 1ª parcela é um Pix imediato cujo QR também autoriza a recorrência
  mensal. Paga a 1ª, o pedido é confirmado e os cupons saem (``processar_aviso``).
- Parcelas iguais em centavos, com o ajuste na 1ª. Até o máximo da conta (2 a 6) e
  com a última vencendo pelo menos 7 dias antes da 1ª sessão do evento.
- Beat de hora em hora: agenda cada parcela no banco (cobr) 3 dias antes do
  vencimento (o BACEN pede pelo menos 2) e confere as enviadas sem aviso.
- Parcela não paga depois das tentativas do banco (3 em 7 dias): os cupons ativos do
  pedido ficam Suspensos e o comprador recebe "Pagar parcela com Pix". Paga a parcela
  (pelo banco ou pelo Pix avulso), os cupons voltam a Ativo.
"""
import logging
from calendar import monthrange
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_DOWN, Decimal

from django.db import IntegrityError, transaction
from django.db.models import Min, Sum
from django.utils import timezone

from .models import AvisoPagamento, Cobranca, ParcelaPix, RecorrenciaPix
from .servicos import FalhaTemporaria, RecusaDaApi, _gerar, novo_txid

log = logging.getLogger(__name__)
MEIO = "pix_auto"
DIAS_ANTES_DA_SESSAO = 7
AGENDAR_DIAS_ANTES = 3
VALIDADE_PIX_AVULSO = timedelta(hours=1)
CENTAVO = Decimal("0.01")


def brl(valor):
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mais_meses(dia, meses):
    """Mesmo dia ``meses`` adiante; dia 31 em mês curto vira o último dia do mês."""
    total = dia.month - 1 + meses
    ano, mes = dia.year + total // 12, total % 12 + 1
    return date(ano, mes, min(dia.day, monthrange(ano, mes)[1]))


@dataclass
class Plano:
    n: int
    primeira: Decimal
    parcela: Decimal
    vencimentos: list

    @property
    def texto(self):
        de, ate = self.vencimentos[0], self.vencimentos[-1]
        mensais = f"{self.n - 1} parcela{'s' if self.n > 2 else ''} mensa{'is' if self.n > 2 else 'l'} de {brl(self.parcela)}"
        periodo = f"em {de:%d/%m/%Y}" if self.n == 2 else f"de {de:%d/%m/%Y} a {ate:%d/%m/%Y}"
        return f"1ª parcela agora de {brl(self.primeira)} + {mensais}, {periodo}"


def plano(total, n, hoje):
    parcela = (total / n).quantize(CENTAVO, ROUND_DOWN)
    return Plano(n, total - parcela * (n - 1), parcela, [mais_meses(hoje, k) for k in range(1, n)])


def conta():
    from configuracoes.models import ContaRecebimento

    c = ContaRecebimento.objects.filter(pk=1).first()
    ok = c and c.situacao == ContaRecebimento.Situacao.CONECTADA and c.banco == "c6" and c.kits_pix_automatico
    return c if ok else None


def limite_da_sessao(evento):
    """Último vencimento possível: 7 dias antes da 1ª sessão ativa (data no fuso do evento). Sem sessão: None."""
    if evento is None:
        return None
    from eventos.models import Sessao

    inicio = Sessao.objects.filter(evento_local__evento=evento, ativa=True).aggregate(m=Min("inicio"))["m"]
    if inicio is None:
        return None
    from comum import datas

    return timezone.localtime(inicio, datas._fuso(evento.fuso_horario)).date() - timedelta(days=DIAS_ANTES_DA_SESSAO)


def opcoes(pedido, agora, evento=None):
    """Planos de 2x até o máximo da conta que cabem antes da 1ª sessão. Vazio = meio indisponível."""
    c = conta()
    if c is None or not pedido.total or pedido.tipo != "kits" or not pedido.comprador.cpf:
        return []
    if evento is None:
        from kits.compra import evento_do_pedido

        evento = evento_do_pedido(pedido)
    hoje, limite = timezone.localdate(agora), limite_da_sessao(evento)
    saida = []
    for n in range(2, c.pix_automatico_parcelas_max + 1):
        p = plano(pedido.total, n, hoje)
        if p.parcela <= 0 or (limite and p.vencimentos[-1] > limite):
            break
        saida.append(p)
    return saida


def motivo_sem_cpf(pedido):
    return conta() is not None and pedido.tipo == "kits" and not pedido.comprador.cpf


# --- Adesão: 1ª parcela + autorização (Jornada 3) ---

def gerar(pedido, api, agora, n, prazo_para_pagar):
    """Cria (ou retoma) a 1ª parcela com o QR que autoriza a recorrência. Mesma ordem de ``gerar_pix``."""
    escolhido = next((p for p in opcoes(pedido, agora) if p.n == n), None)
    if escolhido is None:
        raise ValueError("parcelas")
    comprador = pedido.comprador

    def chamar(cobranca):
        rec, _ = RecorrenciaPix.objects.get_or_create(cobranca=cobranca, defaults={
            "pedido": pedido, "parcelas": n, "valor_primeira": escolhido.primeira, "valor_parcela": escolhido.parcela,
            "data_inicial": escolhido.vencimentos[0], "data_final": escolhido.vencimentos[-1]})
        try:
            if not rec.loc:
                rec.loc = api.criar_location_recorrencia()
                rec.save(update_fields=["loc", "atualizado_em"])
            if not rec.id_rec:
                rec.id_rec = api.criar_recorrencia(
                    contrato=f"KIT-{pedido.numero}", objeto=f"Kit pedido {pedido.numero} em {n}x",
                    devedor_nome=comprador.nome or comprador.email, devedor_cpf=comprador.cpf,
                    data_inicial=rec.data_inicial, data_final=rec.data_final, valor=rec.valor_parcela,
                    loc=rec.loc, txid=cobranca.id_externo)
                rec.save(update_fields=["id_rec", "atualizado_em"])
            api.criar_pix(txid=cobranca.id_externo, valor=cobranca.valor_cobrado, expira_em=cobranca.expira_em)
            qr = api.qr_recorrencia(rec.id_rec, cobranca.id_externo)
            if not qr:
                # Sem o QR composto o comprador pagaria a 1ª sem autorizar as próximas.
                raise RecusaDaApi("O banco não devolveu o QR do Pix Automático (Jornada 3)")
        except RecusaDaApi as erro:
            RecorrenciaPix.objects.filter(pk=rec.pk).update(situacao=RecorrenciaPix.Situacao.FALHOU, erro=str(erro))
            if rec.id_rec:
                transaction.on_commit(lambda: api.cancelar_recorrencia(rec.id_rec))
            raise
        except FalhaTemporaria as erro:
            RecorrenciaPix.objects.filter(pk=rec.pk).update(erro=str(erro))
            raise
        RecorrenciaPix.objects.filter(pk=rec.pk).update(situacao=RecorrenciaPix.Situacao.AGUARDANDO, erro="")
        return {"pix_copia_e_cola": qr}

    dados = {"meio": MEIO, "parcelas": n, "valor_cobrado": escolhido.primeira}
    return _gerar(pedido, api, agora, prazo_para_pagar, dados, chamar)


def ativar(cobranca_id):
    """1ª parcela paga (na transação do aviso): recorrência ativa e parcelas 2..n agendadas."""
    rec = RecorrenciaPix.objects.filter(cobranca_id=cobranca_id).first()
    if rec is None:
        return
    RecorrenciaPix.objects.filter(pk=rec.pk).update(situacao=RecorrenciaPix.Situacao.ATIVA, erro="")
    for numero in range(2, rec.parcelas + 1):
        ParcelaPix.objects.get_or_create(recorrencia=rec, numero=numero, defaults={
            "valor": rec.valor_parcela, "vencimento": mais_meses(rec.data_inicial, numero - 2), "txid": novo_txid()})


def cancelar_na_api(api, cobranca):
    rec = RecorrenciaPix.objects.filter(cobranca=cobranca).first()
    api.cancelar(cobranca.id_externo)
    if rec and rec.id_rec:
        api.cancelar_recorrencia(rec.id_rec)


def marcar_canceladas(cobranca_ids):
    RecorrenciaPix.objects.filter(cobranca_id__in=cobranca_ids).exclude(
        situacao=RecorrenciaPix.Situacao.CONCLUIDA).update(situacao=RecorrenciaPix.Situacao.CANCELADA)


def cancelar_do_pedido(pedido_id, api=None):
    """Kit reembolsado ou evento cancelado: recorrência e parcelas não pagas canceladas; o banco depois do commit."""
    recs = list(RecorrenciaPix.objects.filter(pedido_id=pedido_id, situacao__in=["aguardando", "ativa"]))
    for rec in recs:
        RecorrenciaPix.objects.filter(pk=rec.pk).update(situacao=RecorrenciaPix.Situacao.CANCELADA)
        rec.parcelas_pix.exclude(situacao=ParcelaPix.Situacao.PAGA).update(situacao=ParcelaPix.Situacao.CANCELADA)
        if api is not None and rec.id_rec:
            transaction.on_commit(lambda r=rec: api.cancelar_recorrencia(r.id_rec))
    return len(recs)


def valor_pago(pedido):
    """1ª parcela + parcelas pagas: o teto do reembolso de um kit no Pix Automático."""
    rec = RecorrenciaPix.objects.filter(pedido=pedido, cobranca__situacao="paga").select_related("cobranca").first()
    if rec is None:
        return None
    pagas = rec.parcelas_pix.filter(situacao=ParcelaPix.Situacao.PAGA).aggregate(s=Sum("valor"))["s"] or 0
    return (rec.cobranca.valor_pago or rec.valor_primeira) + pagas


# --- Parcelas: agendar, atraso e pagamento ---

def _suspender_cupons(pedido_id):
    from cupons.models import Cupom

    return Cupom.objects.filter(kit_vendido__pedido_id=pedido_id, situacao=Cupom.Situacao.ATIVO).update(
        situacao=Cupom.Situacao.SUSPENSO)


def _reativar_cupons(pedido_id):
    from cupons.models import Cupom

    if ParcelaPix.objects.filter(recorrencia__pedido_id=pedido_id, situacao=ParcelaPix.Situacao.EM_ATRASO).exists():
        return 0
    return Cupom.objects.filter(kit_vendido__pedido_id=pedido_id, situacao=Cupom.Situacao.SUSPENSO).update(
        situacao=Cupom.Situacao.ATIVO)


def em_atraso(parcela, motivo):
    """Parcela não paga depois das tentativas do banco: suspende os cupons e avisa o comprador."""
    with transaction.atomic():
        if ParcelaPix.objects.filter(pk=parcela.pk, situacao__in=["agendada", "enviada"]).update(
                situacao=ParcelaPix.Situacao.EM_ATRASO, erro=motivo[:500]) != 1:
            return False
        pedido_id = parcela.recorrencia.pedido_id
        _suspender_cupons(pedido_id)
        transaction.on_commit(lambda: _avisar_atraso(parcela.pk))
        return True


def _avisar_atraso(parcela_id):
    from comunicacao import lembretes

    try:
        lembretes.avisar_parcela_em_atraso(parcela_id)
    except Exception:  # noqa: BLE001
        log.exception("aviso_parcela_falhou parcela=%s", parcela_id)


def paga(parcela, agora):
    """Parcela paga (banco ou Pix avulso): cupons de volta se não houver outra em atraso; recorrência concluída na última."""
    if ParcelaPix.objects.filter(pk=parcela.pk).exclude(situacao__in=["paga", "cancelada"]).update(
            situacao=ParcelaPix.Situacao.PAGA, paga_em=agora, erro="") != 1:
        return False
    rec = parcela.recorrencia
    _reativar_cupons(rec.pedido_id)
    if not rec.parcelas_pix.exclude(situacao=ParcelaPix.Situacao.PAGA).exists():
        RecorrenciaPix.objects.filter(pk=rec.pk).update(situacao=RecorrenciaPix.Situacao.CONCLUIDA)
    return True


def agendar_parcelas(agora=None, api=None):
    """Beat: envia ao banco as parcelas que vencem em até 3 dias; confere as enviadas que passaram do prazo."""
    from .cobranca_api import obter_api

    agora = agora or timezone.now()
    hoje = timezone.localdate(agora)
    enviadas = 0
    pendentes = ParcelaPix.objects.filter(situacao=ParcelaPix.Situacao.AGENDADA,
                                          vencimento__lte=hoje + timedelta(days=AGENDAR_DIAS_ANTES)).select_related(
        "recorrencia__pedido")
    for p in pendentes:
        rec = p.recorrencia
        if rec.situacao != RecorrenciaPix.Situacao.ATIVA:
            if p.vencimento <= hoje:
                em_atraso(p, "Autorização do Pix Automático cancelada: a parcela não foi cobrada pelo banco.")
            continue
        api = api or obter_api()
        ParcelaPix.objects.filter(pk=p.pk).update(tentativas=p.tentativas + 1)
        try:
            api.criar_cobranca_recorrente(p.txid, rec.id_rec, p.valor, p.vencimento,
                                          f"Parcela {p.numero}/{rec.parcelas} · pedido {rec.pedido.numero}")
        except (RecusaDaApi, FalhaTemporaria) as erro:
            ParcelaPix.objects.filter(pk=p.pk).update(erro=str(erro)[:500])
            if p.vencimento <= hoje:
                em_atraso(p, f"O banco não agendou a parcela: {erro}")
            continue
        ParcelaPix.objects.filter(pk=p.pk, situacao="agendada").update(situacao=ParcelaPix.Situacao.ENVIADA, enviada_em=agora,
                                                                       erro="")
        enviadas += 1
    # Enviadas sem aviso 8 dias depois do vencimento (fim das 3 tentativas em 7 dias): consulta o banco.
    for p in ParcelaPix.objects.filter(situacao=ParcelaPix.Situacao.ENVIADA, vencimento__lt=hoje - timedelta(days=8)):
        api = api or obter_api()
        try:
            status = str(api.consultar_cobranca_recorrente(p.txid).get("status") or "")
        except (RecusaDaApi, FalhaTemporaria) as erro:
            log.warning("consultar parcela %s falhou: %s", p.pk, erro)
            continue
        if status == "CONCLUIDA":
            paga(p, agora)
        elif status not in ("ATIVA", "CRIADA") or p.vencimento < hoje - timedelta(days=15):
            em_atraso(p, f"O banco não recebeu a parcela ({status or 'sem situação'}).")
    return enviadas


def pix_da_parcela(parcela, api, agora):
    """"Pagar parcela com Pix": Pix comum (txid próprio) para a parcela em atraso; vale 1 hora."""
    if parcela.situacao != ParcelaPix.Situacao.EM_ATRASO:
        return parcela
    if parcela.txid_avulso and parcela.pix_expira_em and parcela.pix_expira_em > agora:
        return parcela
    txid, expira = novo_txid(), agora + VALIDADE_PIX_AVULSO
    resposta = api.criar_pix(txid=txid, valor=parcela.valor, expira_em=expira)
    ParcelaPix.objects.filter(pk=parcela.pk).update(txid_avulso=txid, pix_copia_e_cola=resposta["copia_e_cola"],
                                                    pix_expira_em=expira)
    parcela.refresh_from_db()
    return parcela


# --- Avisos da Cobranca-API ---

def parcela_do_txid(txid):
    if not txid:
        return None
    return (ParcelaPix.objects.filter(txid=txid).first() or ParcelaPix.objects.filter(txid_avulso=txid).first())


def processar_aviso_parcela(chave_evento, parcela, liquidada, valor, payload, agora):
    """Aviso da parcela (cobr ou Pix avulso), idempotente pela chave do evento."""
    anterior = AvisoPagamento.objects.filter(chave_evento=chave_evento).values_list("resultado", flat=True).first()
    if anterior:
        return anterior
    R = AvisoPagamento.Resultado
    try:
        with transaction.atomic():
            aviso = AvisoPagamento.objects.create(
                chave_evento=chave_evento, tipo=f"{MEIO}.parcela", cobranca=parcela.recorrencia.cobranca, payload=payload,
                assinatura_valida=True, processado_em=agora, detalhe=f"parcela {parcela.numero}")
            if not liquidada:
                resultado = R.PROCESSADO if em_atraso(parcela, "O banco não recebeu a parcela depois das tentativas.") else R.DUPLICADO
            elif valor is not None and valor != parcela.valor:
                resultado = R.DIVERGENTE
            else:
                resultado = R.PROCESSADO if paga(parcela, agora) else R.DUPLICADO
            AvisoPagamento.objects.filter(pk=aviso.pk).update(resultado=resultado)
            return resultado
    except IntegrityError:
        anterior = AvisoPagamento.objects.filter(chave_evento=chave_evento).values_list("resultado", flat=True).first()
        if anterior is None:
            raise
        return anterior


def processar_aviso_recorrencia(id_rec, situacao):
    """``pix_automatico.recorrencia``: ``baixado`` = o comprador cancelou a autorização no app do banco."""
    if situacao != "baixado":
        return "ignorado"
    n = RecorrenciaPix.objects.filter(id_rec=id_rec, situacao=RecorrenciaPix.Situacao.ATIVA).update(
        situacao=RecorrenciaPix.Situacao.CANCELADA, cancelada_pelo_pagador=True)
    return "processado" if n else "duplicado"


# --- Telas ---

def texto(rec):
    """'1ª parcela agora de R$ X + N−1 parcelas mensais de R$ Y, de … a …' de uma recorrência gravada."""
    return Plano(rec.parcelas, rec.valor_primeira, rec.valor_parcela,
                 [mais_meses(rec.data_inicial, k) for k in range(rec.parcelas - 1)]).texto


def resumo(pedido):
    """Linha de Meus kits: 'Pix Automático · 2 de 4 parcelas pagas · próxima em dd/mm/aaaa'."""
    rec = RecorrenciaPix.objects.filter(pedido=pedido, cobranca__situacao=Cobranca.Situacao.PAGA).first()
    if rec is None:
        return None
    parcelas = list(rec.parcelas_pix.order_by("numero"))
    pagas = 1 + sum(p.situacao == ParcelaPix.Situacao.PAGA for p in parcelas)
    proxima = next((p for p in parcelas if p.situacao in ("agendada", "enviada")), None)
    atrasadas = [p for p in parcelas if p.situacao == ParcelaPix.Situacao.EM_ATRASO]
    texto = f"Pix Automático · {pagas} de {rec.parcelas} parcelas pagas"
    if proxima:
        texto += f" · próxima de {brl(proxima.valor)} em {proxima.vencimento:%d/%m/%Y}"
    if rec.cancelada_pelo_pagador:
        texto += " · autorização cancelada no banco: as próximas parcelas são pagas com Pix"
    return {"rec": rec, "texto": texto, "atrasadas": atrasadas, "parcelas": parcelas}
