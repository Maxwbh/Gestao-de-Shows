"""Situação do evento: status com transições (HU-011), adiar (HU-017) e cancelar (HU-018).

- Status simples: Rascunho → Publicado ⇄ Vendas encerradas → Realizado; Cancelado a
  partir de qualquer um que não seja final. Cada mudança vai para o histórico e a
  auditoria. O beat marca como Realizado o evento cuja última sessão já passou.
- Adiar: novas data e hora das sessões futuras, motivo e prazo do reembolso. Ingressos e
  cupons de kit continuam valendo; até o prazo, quem não puder ir cancela com reembolso
  integral e na hora (HU-063). Todos recebem "Evento adiado".
- Cancelar: confirmação com o nome do evento. Vendas fecham na hora (o status deixa de
  ser Publicado), reservas e cobranças em aberto são canceladas, todos os ingressos pagos
  do evento são reembolsados (Pix pela Cobranca-API, cartão na fila "Fazer no banco"),
  kits só sem uso dos cupons, cupons exclusivos do evento cancelados e todos avisados.
"""
import logging
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import Max, Q
from django.urls import reverse
from django.utils import timezone

from comum import datas

from .models import Adiamento, AdiamentoSessao, Evento, HistoricoStatusEvento, Sessao
from .publicacao import auditar

log = logging.getLogger(__name__)

St = Evento.Status
FINAIS = {St.REALIZADO, St.CANCELADO}
TRANSICOES = {
    St.RASCUNHO: {St.CANCELADO},  # publicar é pela etapa 4 (HU-143)
    St.PUBLICADO: {St.VENDAS_ENCERRADAS, St.REALIZADO, St.CANCELADO},
    St.VENDAS_ENCERRADAS: {St.PUBLICADO, St.REALIZADO, St.CANCELADO},
    St.REALIZADO: set(),
    St.CANCELADO: set(),
}
ROTULO_ACAO = {St.VENDAS_ENCERRADAS: "Encerrar vendas", St.PUBLICADO: "Reabrir vendas", St.REALIZADO: "Marcar como realizado"}
PRAZOS_REEMBOLSO = (15, 30, 60)


class MudancaRecusada(Exception):
    """Mudança que não pode ser feita; a mensagem vai para a tela."""


def _dmh(momento, evento):
    return datas.exibir(momento, evento.fuso_horario)


# --- Status (HU-011) ---

def acoes(evento, agora):
    """Mudanças de status oferecidas na tela, com o motivo quando não dá."""
    saida = []
    for para in (St.VENDAS_ENCERRADAS, St.PUBLICADO, St.REALIZADO):
        if para not in TRANSICOES[St(evento.status)]:
            continue
        saida.append({"para": para, "rotulo": ROTULO_ACAO[para], "motivo": _impede(evento, para, agora)})
    return saida


def _impede(evento, para, agora):
    if para == St.REALIZADO:
        proxima = Sessao.objects.filter(evento_local__evento=evento, ativa=True, inicio__gt=agora).order_by("inicio").first()
        if proxima:
            return f"Ainda há sessão em {_dmh(proxima.inicio, evento)}"
    return ""


def mudar(evento, para, usuario, agora):
    """Muda o status validando a transição; registra no histórico e na auditoria."""
    para = St(para)
    with transaction.atomic():
        evento = Evento.objects.select_for_update().get(pk=evento.pk)
        de = St(evento.status)
        if para not in TRANSICOES[de]:
            raise MudancaRecusada(f"Um evento {de.label.lower()} não pode passar para {para.label.lower()}.")
        motivo = _impede(evento, para, agora)
        if motivo:
            raise MudancaRecusada(motivo + ".")
        evento.status = para
        campos = ["status", "atualizado_em"]
        if para == St.CANCELADO:
            evento.cancelado_em, evento.cancelado_por = agora, usuario
            campos += ["cancelado_em", "cancelado_por"]
        evento.save(update_fields=campos)
        HistoricoStatusEvento.objects.create(evento=evento, de=de, para=para, usuario=usuario)
        auditar(usuario, "evento.status", evento, {"status": para}, {"status": de})
    return evento


def realizar_passados(agora):
    """Beat: evento publicado ou com vendas encerradas cuja última sessão começou há mais de 12 h vira Realizado."""
    limite = agora - timedelta(hours=12)
    ids = (Evento.objects.filter(status__in=[St.PUBLICADO, St.VENDAS_ENCERRADAS])
           .annotate(ultima=Max("locais__sessoes__inicio", filter=Q(locais__sessoes__ativa=True)))
           .filter(ultima__lt=limite).values_list("pk", flat=True))
    feitos = 0
    for pk in list(ids):
        try:
            mudar(Evento(pk=pk), St.REALIZADO, None, agora)
            feitos += 1
        except MudancaRecusada:
            continue
    return feitos


# --- Quem recebe os avisos ---

def _itens_pagos(evento, sessoes=None):
    from financeiro.reembolsos import REEMBOLSAVEIS
    from pedidos.models import ItemPedido

    qs = ItemPedido.objects.filter(situacao=ItemPedido.Situacao.ATIVO, pedido__situacao__in=REEMBOLSAVEIS)
    if sessoes is not None:
        return qs.filter(tipo=ItemPedido.Tipo.INGRESSO, sessao__in=sessoes)
    return qs.filter(Q(sessao__evento_local__evento=evento) | Q(kit__evento=evento))


def destinatarios(evento, sessoes=None):
    """E-mail → nome: participantes e compradores dos ingressos pagos e titulares dos kits do evento."""
    from comunicacao.avisos import titulares_de_kit

    saida = {}
    for item in _itens_pagos(evento, sessoes).select_related("pedido__comprador"):
        comprador = item.pedido.comprador
        saida.setdefault(comprador.email.lower(), comprador.nome or comprador.email)
        if item.participante_email:
            saida.setdefault(item.participante_email.lower(), item.participante_nome or item.participante_email)
    for u in titulares_de_kit(evento):
        saida.setdefault(u.email.lower(), u.nome or u.email)
    return saida


@dataclass
class Contagem:
    participantes: int = 0
    pedidos: int = 0
    titulares: int = 0
    emails: int = 0


def contar(evento, sessoes=None):
    from comunicacao.avisos import titulares_de_kit
    from pedidos.models import ItemPedido

    itens = _itens_pagos(evento, sessoes)
    return Contagem(
        participantes=itens.filter(tipo=ItemPedido.Tipo.INGRESSO).count(),
        pedidos=itens.values("pedido").distinct().count(),
        titulares=titulares_de_kit(evento).count(),
        emails=len(destinatarios(evento, sessoes)),
    )


# --- Adiar (HU-017) ---

def sessoes_adiaveis(evento, agora):
    """Só sessão com data divulgada e ainda por acontecer (informar a 1ª data não é adiamento)."""
    return list(Sessao.objects.filter(evento_local__evento=evento, ativa=True, inicio__gt=agora)
                .select_related("evento_local__local").order_by("inicio"))


@dataclass
class LeituraAdiamento:
    novas: dict = field(default_factory=dict)  # sessao.pk → texto
    motivo: str = ""
    prazo: int = 30
    estender: bool = True


@dataclass
class AdiamentoValido:
    mudancas: list  # [(sessao, nova)]
    motivo: str
    prazo: int
    estender: bool
    reembolso_ate: object
    contagem: Contagem


def ler_adiamento(post, sessoes):
    prazo = post.get("prazo", "30")
    return LeituraAdiamento(
        novas={s.pk: (post.get(f"nova-{s.pk}") or "").strip() for s in sessoes},
        motivo=(post.get("motivo") or "").strip()[:1000],
        prazo=int(prazo) if prazo.isdecimal() and int(prazo) in PRAZOS_REEMBOLSO else 30,
        estender=post.get("estender") == "1",
    )


def leitura_inicial(evento, sessoes):
    return LeituraAdiamento(novas={s.pk: _dmh(s.inicio, evento) for s in sessoes})


def validar_adiamento(evento, sessoes, leitura, agora):
    """(AdiamentoValido | None, erros por campo)."""
    erros, mudancas = {}, []
    for s in sessoes:
        texto = leitura.novas.get(s.pk, "")
        nova = datas.ler_data_hora(texto, evento.fuso_horario)
        if not texto or nova is None:
            erros[f"nova-{s.pk}"] = "Informe a data e a hora no formato dd/mm/aaaa hh:mm."
        elif nova != s.inicio:
            if nova <= agora:
                erros[f"nova-{s.pk}"] = "A nova data precisa ser no futuro."
            else:
                mudancas.append((s, nova))
    if not erros and not mudancas:
        erros["geral"] = "Mude a data ou a hora de pelo menos uma sessão."
    chaves = {}
    for s in sessoes:
        nova = dict((m[0].pk, m[1]) for m in mudancas).get(s.pk, s.inicio)
        chave = (s.evento_local_id, nova)
        if chave in chaves:
            erros[f"nova-{s.pk}"] = "Já há outra sessão neste local nesse mesmo horário."
        chaves[chave] = s.pk
    if not leitura.motivo:
        erros["motivo"] = "Informe o motivo. Ele vai no e-mail aos participantes."
    if erros:
        return None, erros
    fuso = ZoneInfo(evento.fuso_horario)
    dia = (agora.astimezone(fuso) + timedelta(days=leitura.prazo)).date()
    return AdiamentoValido(mudancas, leitura.motivo, leitura.prazo, leitura.estender,
                           datetime.combine(dia, time(23, 59), tzinfo=fuso),
                           contar(evento, [s for s, _ in mudancas])), {}


def adiar(evento, valido, usuario, agora):
    """Grava as novas datas, estende validades de cupom (se marcado) e avisa todos depois do commit."""
    from cupons.models import Cupom

    mudancas = sorted(valido.mudancas, key=lambda m: m[1] - m[0].inicio, reverse=True)
    try:
        with transaction.atomic():
            # Duas confirmações ao mesmo tempo (plano de UX, C6): a segunda espera a primeira e encontra
            # as datas já mudadas, então não grava outro adiamento nem repete e-mails e cupons.
            Evento.objects.select_for_update().filter(pk=evento.pk).first()
            atuais = dict(Sessao.objects.select_for_update().filter(pk__in=[s.pk for s, _ in mudancas])
                          .values_list("pk", "inicio"))
            if all(atuais.get(s.pk) == nova for s, nova in mudancas):
                raise MudancaRecusada("Este adiamento já foi registrado. Confira as novas datas na tela do evento.")
            if any(atuais.get(s.pk) != s.inicio for s, _ in mudancas):
                raise MudancaRecusada("As datas mudaram enquanto você confirmava. Revise o adiamento de novo.")
            ad = Adiamento.objects.create(evento=evento, motivo=valido.motivo, prazo_reembolso_ate=valido.reembolso_ate.date(),
                                          estender_validade_cupons=valido.estender, feito_por=usuario,
                                          participantes_avisados=valido.contagem.emails)
            maior, registro = timedelta(0), []
            for sessao, nova in mudancas:
                registro.append({"sessao": sessao.pk, "antes": sessao.inicio.isoformat(), "depois": nova.isoformat()})
                delta = nova - sessao.inicio
                maior = max(maior, delta)
                AdiamentoSessao.objects.create(adiamento=ad, sessao=sessao, inicio_anterior=sessao.inicio, inicio_novo=nova)
                sessao.inicio = nova
                sessao.termino = sessao.termino + delta if sessao.termino else None
                sessao.abertura_portoes = sessao.abertura_portoes + delta if sessao.abertura_portoes else None
                sessao.save(update_fields=["inicio", "termino", "abertura_portoes", "atualizado_em"])
            estendidos = 0
            if valido.estender and maior > timedelta(0):
                ultima = max(n for _, n in mudancas)
                for cupom in Cupom.objects.filter(eventos=evento, valido_ate__isnull=False, valido_ate__lt=ultima,
                                                  valido_ate__gte=agora):
                    cupom.valido_ate += maior
                    cupom.save(update_fields=["valido_ate", "atualizado_em"])
                    estendidos += 1
            auditar(usuario, "evento.adiar", evento, {
                "motivo": valido.motivo, "reembolso_ate": valido.reembolso_ate.date().isoformat(),
                "sessoes": registro,
                "cupons_estendidos": estendidos})
            transaction.on_commit(lambda: _agendar("adiado", ad.pk))
    except IntegrityError as erro:
        raise MudancaRecusada("Duas sessões ficariam no mesmo local e horário.") from erro
    return ad


def adiamento_vigente(sessao_ids, agora):
    """Adiamento das sessões com o prazo de reembolso ainda aberto (HU-017 → HU-063)."""
    hoje = timezone.localdate(agora)
    return (Adiamento.objects.filter(sessoes__sessao_id__in=sessao_ids, prazo_reembolso_ate__gte=hoje)
            .order_by("-prazo_reembolso_ate").first())


# --- Cancelar (HU-018) ---

@dataclass
class PreviaCancelamento:
    pedidos: int = 0
    pix: int = 0
    cartao: int = 0
    gratuitos: int = 0
    valor: Decimal = Decimal("0")
    kits_sem_uso: int = 0
    kits_com_uso: int = 0
    reservas: int = 0
    contagem: Contagem = None


def _pedidos_abertos(evento):
    from pedidos.models import Pedido

    return Pedido.objects.filter(
        Q(itens__sessao__evento_local__evento=evento) | Q(itens__kit__evento=evento),
        situacao__in=[Pedido.Situacao.RESERVADO, Pedido.Situacao.AGUARDANDO_PAGAMENTO]).distinct()


def _a_reembolsar(evento):
    """{pedido: [itens]} com os ingressos ainda não usados e os kits sem uso do evento."""
    from financeiro.reembolsos import kit_usado
    from pedidos.models import ItemPedido

    saida, com_uso = {}, 0
    for item in _itens_pagos(evento).select_related("pedido", "ingresso").order_by("pedido_id", "pk"):
        if item.tipo == ItemPedido.Tipo.KIT and kit_usado(item):
            com_uso += 1
            continue
        if item.tipo == ItemPedido.Tipo.INGRESSO and getattr(item, "ingresso", None) and item.ingresso.situacao == "usado":
            continue
        saida.setdefault(item.pedido, []).append(item)
    return saida, com_uso


def previa_cancelamento(evento):
    from financeiro.reembolsos import meio
    from pedidos.models import ItemPedido

    grupos, com_uso = _a_reembolsar(evento)
    p = PreviaCancelamento(kits_com_uso=com_uso, reservas=_pedidos_abertos(evento).count(), contagem=contar(evento))
    for pedido, itens in grupos.items():
        valor = sum((i.valor_final for i in itens), Decimal("0"))
        p.pedidos += 1
        p.valor += valor
        p.kits_sem_uso += sum(1 for i in itens if i.tipo == ItemPedido.Tipo.KIT)
        if not valor:
            p.gratuitos += 1
        elif meio(pedido) == "cartao":
            p.cartao += 1
        else:
            p.pix += 1
    return p


def cancelar(evento, nome_digitado, motivo, usuario, agora, api=None):
    """Cancela o evento. Os reembolsos, os cupons e os e-mails rodam depois do commit (worker).

    A venda fecha na hora: carrinho, kit e cupom só valem para evento Publicado.
    """
    from pagamentos.servicos import cancelar_pedido_aberto

    if " ".join((nome_digitado or "").split()) != " ".join(evento.nome.split()):
        raise MudancaRecusada("Digite o nome do evento exatamente como aparece para confirmar.")
    with transaction.atomic():
        evento = mudar(evento, St.CANCELADO, usuario, agora)
        evento.motivo_cancelamento = (motivo or "").strip()[:1000]
        evento.save(update_fields=["motivo_cancelamento"])
        abertos = list(_pedidos_abertos(evento).values_list("pk", flat=True))
        for pk in abertos:
            cancelar_pedido_aberto(pk, api)
        avisar = destinatarios(evento)
        auditar(usuario, "evento.cancelar", evento, {"motivo": evento.motivo_cancelamento, "reservas_canceladas": len(abertos),
                                                      "avisados": len(avisar)})
        transaction.on_commit(lambda: _agendar("cancelado", evento.pk, usuario.pk if usuario else None, avisar))
    return evento


def reembolsar_cancelado(evento_id, usuario_id=None, api=None):
    """Worker: um reembolso por pedido (só os itens deste evento), cada um na sua transação."""
    from contas.models import Usuario
    from cupons.models import Cupom
    from financeiro import reembolsos as rb

    evento = Evento.objects.get(pk=evento_id)
    usuario = Usuario.objects.filter(pk=usuario_id).first() if usuario_id else None
    grupos, _ = _a_reembolsar(evento)
    feitos = 0
    for pedido, itens in grupos.items():
        try:
            rb.por_evento(pedido, itens, usuario, f"Evento cancelado: {evento.nome}", timezone.now(), api)
            feitos += 1
        except rb.ReembolsoRecusado as erro:
            log.warning("reembolso_cancelamento_falhou pedido=%s erro=%s", pedido.pk, erro)
    Cupom.objects.filter(eventos=evento).exclude(situacao__in=[Cupom.Situacao.CANCELADO, Cupom.Situacao.FINALIZADO]).exclude(
        eventos__in=Evento.objects.exclude(pk=evento.pk)).update(situacao=Cupom.Situacao.CANCELADO, atualizado_em=timezone.now())
    return feitos


def acompanhamento(evento):
    """Reembolsos do cancelamento por situação (HU-018): concluídos, pendentes e com falha."""
    from financeiro.models import Reembolso

    qs = Reembolso.objects.filter(origem=Reembolso.Origem.CANCELAMENTO_EVENTO).filter(
        Q(itens__item__sessao__evento_local__evento=evento) | Q(itens__item__kit__evento=evento)).distinct()
    S = Reembolso.Situacao
    return {
        "concluidos": qs.filter(situacao=S.CONCLUIDO).count(),
        "processando": qs.filter(situacao=S.EM_PROCESSAMENTO).count(),
        "banco": qs.filter(situacao=S.FAZER_NO_BANCO).count(),
        "falhou": qs.filter(situacao=S.FALHOU).count(),
        "total": qs.count(),
    }


# --- E-mails "Evento adiado" e "Evento cancelado" ---

MODELOS = {
    "evento_adiado": {
        "nome": "Evento adiado", "assunto": "{evento} foi adiado: nova data",
        "corpo": ("Olá, {nome}.\n\nO {evento} foi adiado.\n\nMotivo: {motivo}\n\nNovas datas:\n{sessoes}\n\n"
                  "Seus ingressos e os cupons de kit continuam válidos para a nova data; você não precisa fazer nada.\n\n"
                  "Se não puder ir, peça o reembolso integral até {prazo} em Meus ingressos: {link}\n"),
    },
    "evento_cancelado": {
        "nome": "Evento cancelado", "assunto": "{evento} foi cancelado",
        "corpo": ("Olá, {nome}.\n\nO {evento} foi cancelado.{motivo}\n\n"
                  "O valor pago pelos ingressos (e pelos kits sem uso de cupom) volta pelo mesmo meio de pagamento, "
                  "sem você precisar pedir: Pix em instantes; cartão pela produtora, no prazo do seu banco. "
                  "Você recebe um e-mail quando o reembolso for concluído.\n\nAcompanhe em Meus ingressos: {link}\n"),
    },
}


def _agendar(tipo, ref_id, usuario_id=None, avisar=None):
    from . import tasks

    try:
        if tipo == "adiado":
            tasks.avisar_adiamento.delay(ref_id)
        else:
            tasks.cancelar_evento_depois.delay(ref_id, usuario_id, avisar)
    except Exception:  # noqa: BLE001 — sem fila, roda aqui mesmo
        log.exception("fila_indisponivel tipo=%s ref=%s", tipo, ref_id)
        if tipo == "adiado":
            avisar_adiamento(ref_id)
        else:
            from pagamentos.cobranca_api import obter_api

            reembolsar_cancelado(ref_id, usuario_id, obter_api())
            avisar_cancelamento(ref_id, avisar)


def _sessoes_txt(evento):
    linhas = []
    for s in Sessao.objects.filter(evento_local__evento=evento, ativa=True).select_related("evento_local__local").order_by("inicio"):
        linhas.append(f"- {_dmh(s.inicio, evento)} · {s.local.nome}")
    return "\n".join(linhas) or "- a definir"


def _enviar_a_todos(codigo, chave, evento, destinos, valores, anexos=()):
    from comunicacao.models import ModeloEmail
    from kits.servicos import _enviar, _modelo

    modelo = _modelo(ModeloEmail.Codigo(codigo), MODELOS[codigo])
    ok = 0
    for email, nome in destinos.items():
        ok += _enviar(modelo, f"{chave}:{email}", email, {**valores, "nome": nome}, evento, anexos=anexos)
    return ok


def avisar_adiamento(adiamento_id):
    ad = Adiamento.objects.select_related("evento").get(pk=adiamento_id)
    sessoes = [x.sessao for x in ad.sessoes.select_related("sessao")]
    valores = {"evento": ad.evento.nome, "motivo": ad.motivo, "sessoes": _sessoes_txt(ad.evento),
               "prazo": ad.prazo_reembolso_ate.strftime("%d/%m/%Y"), "link": settings.SITE_URL + reverse("pedidos:meus_ingressos")}
    from pedidos import agenda

    # O .ics com o mesmo identificador troca a data na agenda de quem já adicionou (HU-045).
    convite = ("agenda.ics", agenda.ics(Sessao.objects.filter(pk__in=[s.pk for s in sessoes]).select_related(
        "evento_local__evento", "evento_local__local").order_by("inicio")), "text/calendar; method=PUBLISH; charset=utf-8")
    return _enviar_a_todos("evento_adiado", f"adiamento:{ad.pk}", ad.evento, destinatarios(ad.evento, sessoes), valores, [convite])


def avisar_cancelamento(evento_id, destinos):
    evento = Evento.objects.get(pk=evento_id)
    motivo = f"\n\nMotivo: {evento.motivo_cancelamento}" if evento.motivo_cancelamento else ""
    valores = {"evento": evento.nome, "motivo": motivo, "link": settings.SITE_URL + reverse("pedidos:meus_ingressos")}
    from pedidos import agenda

    # METHOD:CANCEL com os mesmos identificadores apaga o compromisso da agenda (HU-045).
    convite = ("agenda.ics", agenda.ics(Sessao.objects.filter(evento_local__evento=evento).select_related(
        "evento_local__evento", "evento_local__local").order_by("inicio"), cancelar=True),
        "text/calendar; method=CANCEL; charset=utf-8")
    return _enviar_a_todos("evento_cancelado", f"cancelamento:{evento.pk}", evento, destinos, valores, [convite])
