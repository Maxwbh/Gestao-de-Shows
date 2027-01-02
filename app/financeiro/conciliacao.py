"""Conciliação pedido × banco pela Cobranca-API (HU-083).

Para cada cobrança do período (Pix, cartão pelo link e Pix Automático), o sistema pergunta ao banco
se ela foi paga e, no Pix, quanto: ``GET /pix/{txid}``, ``GET /checkout/{id}`` e
``GET /pix-automatico/cobrancas/{txid}``. Também lista os Pix recebidos no período
(``GET /pix/recebidos``) para achar dinheiro que entrou sem pedido. Taxas do cartão e líquido do
banco ficam fora (usuário, 04/12/2026).

O link do cartão não traz o valor normalizado: no cartão a conferência é só de situação. Vendas da
bilheteria não passam pelo banco e ficam fora.

Cada diferença vira uma ``Divergencia`` aberta. Repetir a conferência não duplica: a mesma
divergência aberta é reaproveitada, e a que voltou a bater é fechada sozinha.
"""
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.utils import timezone

from pagamentos.models import Cobranca
from pagamentos.servicos import FalhaTemporaria, RecusaDaApi
from pedidos.carrinho import brl
from pedidos.models import Pedido

from .models import Conciliacao, Divergencia

FUSO = ZoneInfo("America/Sao_Paulo")
MAX_DIAS = 31
T = Divergencia.Tipo
SITUACOES = [Cobranca.Situacao.PAGA, Cobranca.Situacao.CRIADA, Cobranca.Situacao.EXPIRADA, Cobranca.Situacao.CANCELADA]
NOTA_AUTOMATICA = "Conferido de novo: sistema e banco batem."


class PeriodoInvalido(Exception):
    pass


def intervalo(de, ate):
    if ate < de:
        raise PeriodoInvalido("A data final é anterior à inicial.")
    if (ate - de).days + 1 > MAX_DIAS:
        raise PeriodoInvalido(f"Escolha até {MAX_DIAS} dias por conferência.")
    return datetime.combine(de, time.min, tzinfo=FUSO), datetime.combine(ate + timedelta(days=1), time.min, tzinfo=FUSO)


def _consultar(api, c):
    if c.meio == "pix":
        return api.consultar_pix(c.id_externo)
    if c.meio == "cartao":
        return api.consultar_link(c.id_link) if c.id_link else None
    if c.meio == "pix_auto":
        return api.consultar_pix_automatico(c.id_externo)
    return None


def _comparar(c, banco):
    """(tipo, detalhe, valor_sistema, valor_banco) ou None se bate."""
    pago_sistema = c.pago_em is not None
    valor_sistema = (c.valor_pago or c.valor_cobrado) if pago_sistema else c.valor_cobrado
    if banco["pago"] and not pago_sistema:
        return T.PAGO_NO_BANCO, f"Cobrança {c.get_situacao_display().lower()} no sistema", valor_sistema, banco["valor"]
    if pago_sistema and not banco["pago"]:
        dica = " Pode ser estorno ou chargeback." if c.meio == "cartao" else ""
        return T.NAO_PAGO_NO_BANCO, f"No banco: {banco['status'] or 'sem situação'}.{dica}", valor_sistema, banco["valor"]
    if pago_sistema and banco["valor"] is not None and banco["valor"] != valor_sistema:
        return T.VALOR, f"Diferença de {brl(abs(banco['valor'] - valor_sistema))}", valor_sistema, banco["valor"]
    return None


def _registrar(conc, tipo, identificador, **campos):
    """Cria a divergência; se a mesma já está aberta, só atualiza. Devolve True se é nova."""
    aberta = Divergencia.objects.filter(tipo=tipo, identificador=identificador, resolvida_em__isnull=True).first()
    if aberta:
        Divergencia.objects.filter(pk=aberta.pk).update(**{k: v for k, v in campos.items() if k in ("detalhe", "valor_banco")})
        return False
    try:
        with transaction.atomic():
            Divergencia.objects.create(conciliacao=conc, tipo=tipo, identificador=identificador[:80], **campos)
        return True
    except IntegrityError:  # outra conferência ao mesmo tempo
        return False


def _fechar_as_que_batem(identificador, agora):
    Divergencia.objects.filter(identificador=identificador, resolvida_em__isnull=True).exclude(tipo=T.SEM_PEDIDO).update(
        resolvida_em=agora, nota=NOTA_AUTOMATICA)


def _fechar_nao_consultada(identificador, agora):
    """O banco respondeu desta vez: a falha de comunicação anterior deixa de valer (a diferença, se houver, fica)."""
    Divergencia.objects.filter(identificador=identificador, tipo=T.NAO_CONSULTADO, resolvida_em__isnull=True).update(
        resolvida_em=agora, nota="Consultado de novo: o banco respondeu.")


def conciliar(de, ate, api, usuario=None, agora=None):
    """Confere as cobranças criadas no período e os Pix recebidos. Devolve a Conciliacao."""
    agora = agora or timezone.now()
    inicio, fim = intervalo(de, ate)
    conc = Conciliacao.objects.create(de=de, ate=ate, executada_por=usuario)
    novas = conferidas = diferencas = sem_resposta = 0
    cobrancas = (Cobranca.objects.filter(criado_em__gte=inicio, criado_em__lt=fim, situacao__in=SITUACOES)
                 .exclude(pedido__situacao=Pedido.Situacao.CHARGEBACK).select_related("pedido").order_by("pk"))
    for c in cobrancas:
        identificador = c.id_link if c.meio == "cartao" and c.id_link else c.id_externo
        comum = {"cobranca": c, "pedido": c.pedido}
        try:
            banco = _consultar(api, c)
        except (FalhaTemporaria, RecusaDaApi) as erro:
            sem_resposta += 1
            novas += _registrar(conc, T.NAO_CONSULTADO, identificador, detalhe=str(erro)[:300], **comum)
            continue
        if banco is None:
            continue
        conferidas += 1
        diferenca = _comparar(c, banco)
        if diferenca is None:
            _fechar_as_que_batem(identificador, agora)
            continue
        diferencas += 1
        _fechar_nao_consultada(identificador, agora)
        tipo, detalhe, valor_sistema, valor_banco = diferenca
        novas += _registrar(conc, tipo, identificador, detalhe=detalhe[:300], valor_sistema=valor_sistema,
                            valor_banco=valor_banco, **comum)
    n_recebidos = 0
    try:
        recebidos = api.pix_recebidos(inicio, fim)
    except (FalhaTemporaria, RecusaDaApi) as erro:
        conc.erro = f"Pix recebidos: {erro}"[:1000]
        recebidos = []
    conhecidos = set(Cobranca.objects.filter(id_externo__in=[r["txid"] for r in recebidos if r["txid"]])
                     .values_list("id_externo", flat=True))
    for r in recebidos:
        n_recebidos += 1
        if r["txid"] and r["txid"] in conhecidos:
            continue
        detalhe = "Pix sem txid (QR estático ou transferência)" if not r["txid"] else f"txid {r['txid']} não é de nenhum pedido"
        novas += _registrar(conc, T.SEM_PEDIDO, r["e2eid"] or r["txid"], detalhe=detalhe, valor_banco=r["valor"])
    abertas = Divergencia.objects.filter(resolvida_em__isnull=True).count()
    Conciliacao.objects.filter(pk=conc.pk).update(conferidas=conferidas, recebidos=n_recebidos, novas=novas, erro=conc.erro,
                                                  diferencas=diferencas, sem_resposta=sem_resposta, abertas=abertas)
    conc.refresh_from_db()
    return conc


def resolver(divergencia, usuario, nota, agora=None):
    nota = " ".join((nota or "").split())
    if len(nota) < 5:
        return "Conte o que foi feito (pelo menos 5 letras)."
    if Divergencia.objects.filter(pk=divergencia.pk, resolvida_em__isnull=True).update(
            resolvida_em=agora or timezone.now(), resolvida_por=usuario, nota=nota[:1000]) != 1:
        return "Esta divergência já foi resolvida."
    return ""


def automatica(api, agora=None):
    """Conferência diária (worker): o dia anterior, com aviso ao Financeiro se houver divergência nova."""
    from .chargebacks import destinatarios

    agora = agora or timezone.now()
    ontem = agora.astimezone(FUSO).date() - timedelta(days=1)
    conc = conciliar(ontem, ontem, api, agora=agora)
    if conc.novas and (para := destinatarios()):
        from django.conf import settings
        from django.urls import reverse

        send_mail(f"Conciliação de {ontem:%d/%m/%Y}: {conc.novas} divergência(s) nova(s)",
                  f"A conferência automática achou {conc.novas} divergência(s) entre os pedidos e o banco.\n\n"
                  f"Veja e resolva: {settings.SITE_URL}{reverse('financeiro:conciliacao')}\n", None, para)
    return conc
