"""Comunicações automáticas agendadas do evento (HU-091).

O produtor escolhe um modelo (o lembrete do sistema ou um personalizado) e quando enviar:
após a compra (X horas depois de o ingresso ser emitido), X dias ou X horas antes da sessão,
ou X horas depois do fim da sessão. A varredura do beat (a cada 15 minutos) manda um e-mail por
ingresso, para o participante, e cada envio fica no log (EnvioEmail) com chave de idempotência.
A chave leva o início da sessão: se o evento for adiado, o lembrete vale de novo para a nova data.
Falha de envio é tentada de novo nas próximas varreduras, até ``MAX_TENTATIVAS``.
"""
import logging
from datetime import timedelta

from django.core.mail import EmailMessage
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from contas.equipe import auditar

from .models import ComunicacaoAgendada, EnvioEmail, ModeloEmail

log = logging.getLogger(__name__)
G = ComunicacaoAgendada.Gatilho
MAX_TENTATIVAS = 5
DURACAO_PADRAO = timedelta(hours=3)  # sessão sem término informado
JANELA_APOS = timedelta(hours=48)  # depois disso, "após o evento" não sai mais (evita mandar coisa velha)
MODELO_LEMBRETE = {
    "nome": "Lembrete antes do evento", "assunto": "Lembrete: {evento} em {data}",
    "corpo": ("Olá, {nome}.\n\nO {evento} está chegando: {data}.\nLocal: {local}\n\n"
              "Seu ingresso (com o QR Code para a entrada): {link_ingresso}\n\nPedido #{pedido}. Até lá!\n"),
}
UNIDADE = {G.APOS_COMPRA: "horas", G.DIAS_ANTES: "dias", G.HORAS_ANTES: "horas", G.APOS_EVENTO: "horas"}


class AgendadaRecusada(Exception):
    pass


def modelos_disponiveis():
    from .modelos import garantir_todos

    garantir_todos()
    return list(ModeloEmail.objects.filter(ativo=True, codigo__in=[ModeloEmail.Codigo.LEMBRETE_EVENTO,
                                                                    ModeloEmail.Codigo.PERSONALIZADO]).order_by("-sistema", "nome"))


def descrever(c):
    n = c.deslocamento
    if c.gatilho == G.APOS_COMPRA:
        return "Logo após a compra" if n == 0 else f"{n} hora{'s' if n != 1 else ''} depois da compra"
    if c.gatilho == G.DIAS_ANTES:
        return f"{n} dia{'s' if n != 1 else ''} antes da sessão"
    if c.gatilho == G.HORAS_ANTES:
        return f"{n} hora{'s' if n != 1 else ''} antes da sessão"
    return "No fim da sessão" if n == 0 else f"{n} hora{'s' if n != 1 else ''} depois do fim da sessão"


def ler(post):
    return {"modelo": (post.get("modelo") or "").strip(), "gatilho": (post.get("gatilho") or "").strip(),
            "deslocamento": (post.get("deslocamento") or "").strip()}


def validar(d):
    erros = {}
    modelo = None
    if d["modelo"].isdecimal():
        modelo = next((m for m in modelos_disponiveis() if m.pk == int(d["modelo"])), None)
    if not modelo:
        erros["modelo"] = "Escolha o modelo do e-mail."
    if d["gatilho"] not in G.values:
        erros["gatilho"] = "Escolha quando enviar."
    n = int(d["deslocamento"]) if d["deslocamento"].isdecimal() else None
    if n is None:
        erros["deslocamento"] = "Informe um número (0 ou mais)."
    elif d["gatilho"] in (G.DIAS_ANTES, G.HORAS_ANTES) and n == 0:
        erros["deslocamento"] = "Antes da sessão: ao menos 1."
    elif n > (60 if d["gatilho"] == G.DIAS_ANTES else 720):
        erros["deslocamento"] = "Prazo longo demais (até 60 dias ou 720 horas)."
    return modelo, n, erros


def criar(evento, modelo, gatilho, deslocamento, usuario):
    c = ComunicacaoAgendada.objects.create(evento=evento, modelo=modelo, gatilho=gatilho, deslocamento=deslocamento)
    auditar(usuario, "comunicacao.criar", "evento", evento.pk,
            depois={"comunicacao": c.pk, "modelo": modelo.nome, "quando": descrever(c)})
    return c


def alternar(c, usuario):
    c.ativa = not c.ativa
    c.save(update_fields=["ativa", "atualizado_em"])
    auditar(usuario, "comunicacao.ativar" if c.ativa else "comunicacao.pausar", "evento", c.evento_id, depois={"comunicacao": c.pk})


def excluir(c, usuario):
    if EnvioEmail.objects.filter(chave_idempotencia__startswith=f"agendada:{c.pk}:").exists():
        raise AgendadaRecusada("Esta comunicação já enviou e-mails e fica no log. Pause em vez de excluir.")
    auditar(usuario, "comunicacao.excluir", "evento", c.evento_id, antes={"comunicacao": c.pk, "quando": descrever(c)})
    c.delete()


def resumo(c):
    envios = EnvioEmail.objects.filter(chave_idempotencia__startswith=f"agendada:{c.pk}:")
    return {"enviados": envios.filter(situacao=EnvioEmail.Situacao.ENVIADO).count(),
            "falhas": envios.filter(situacao=EnvioEmail.Situacao.FALHOU).count()}


def _ingressos(c, agora):
    """Ingressos que já devem receber a comunicação ``c`` agora."""
    from eventos.models import Evento
    from pedidos.models import Ingresso

    if c.evento.status in (Evento.Status.RASCUNHO, Evento.Status.CANCELADO):
        return Ingresso.objects.none()
    # Lote de entidade (HU-196) vai todo para o e-mail de quem gerou: não recebe uma comunicação por ingresso.
    base = Ingresso.objects.filter(sessao__evento_local__evento=c.evento, sessao__ativa=True,
                                   item__pedido__lote_cortesia__isnull=True)
    validos = base.filter(situacao=Ingresso.Situacao.DISPONIVEL)
    n = c.deslocamento
    if c.gatilho == G.APOS_COMPRA:
        return validos.filter(emitido_em__gte=c.criado_em, emitido_em__lte=agora - timedelta(hours=n), sessao__inicio__gt=agora)
    if c.gatilho in (G.DIAS_ANTES, G.HORAS_ANTES):
        delta = timedelta(days=n) if c.gatilho == G.DIAS_ANTES else timedelta(hours=n)
        return validos.filter(sessao__inicio__gt=agora, sessao__inicio__lte=agora + delta)
    # Após o evento: o fim é o término informado ou o início + 3 h.
    candidatos = base.filter(situacao__in=[Ingresso.Situacao.DISPONIVEL, Ingresso.Situacao.USADO],
                             sessao__inicio__lte=agora, sessao__inicio__gte=agora - timedelta(hours=n) - JANELA_APOS - timedelta(days=2))
    ids = []
    for i in candidatos.select_related("sessao"):
        fim = (i.sessao.termino or i.sessao.inicio + DURACAO_PADRAO) + timedelta(hours=n)
        if fim <= agora < fim + JANELA_APOS:
            ids.append(i.pk)
    return base.filter(pk__in=ids)


def _chave(c, ingresso):
    return f"agendada:{c.pk}:{ingresso.pk}:{ingresso.sessao.inicio:%Y%m%d%H%M}"


def _enviar(c, ingresso):
    from pedidos.emissao import detalhes, link_acesso

    from .modelos import preencher

    d = detalhes(ingresso)
    pedido = ingresso.item.pedido
    valores = {"nome": ingresso.participante_nome, "evento": d["evento"], "data": d["sessao"], "local": d["local"],
               "link_ingresso": link_acesso(ingresso), "pedido": pedido.numero}
    chave = _chave(c, ingresso)
    assunto = preencher(c.modelo.assunto, valores)[:200]
    envio, _ = EnvioEmail.objects.get_or_create(chave_idempotencia=chave, defaults={
        "modelo": c.modelo, "destinatario_email": ingresso.participante_email, "usuario": pedido.comprador,
        "evento": c.evento, "pedido": pedido, "ingresso": ingresso, "assunto": assunto})
    with transaction.atomic():
        envio = EnvioEmail.objects.select_for_update().get(pk=envio.pk)
        if envio.situacao == EnvioEmail.Situacao.ENVIADO or envio.tentativas >= MAX_TENTATIVAS:
            return None
        envio.tentativas += 1
        try:
            EmailMessage(assunto, preencher(c.modelo.corpo, valores), to=[envio.destinatario_email]).send()
        except Exception as erro:  # noqa: BLE001 — fica no log e a próxima varredura tenta de novo
            log.warning("email_falhou envio=%s erro=%s", envio.pk, type(erro).__name__)
            envio.situacao, envio.erro = EnvioEmail.Situacao.FALHOU, f"{type(erro).__name__}: {erro}"[:2000]
        else:
            envio.situacao, envio.erro, envio.enviado_em = EnvioEmail.Situacao.ENVIADO, "", timezone.now()
        envio.save(update_fields=["situacao", "erro", "enviado_em", "tentativas"])
    return envio.situacao


def varrer(agora=None):
    """Beat: manda o que já venceu em todas as comunicações ativas. Devolve quantos e-mails saíram."""
    agora = agora or timezone.now()
    enviados = 0
    for c in ComunicacaoAgendada.objects.filter(ativa=True, modelo__ativo=True).select_related("evento", "modelo"):
        # Já enviados ou sem mais tentativas: nem carrega os dados do ingresso.
        prontos = set(EnvioEmail.objects.filter(chave_idempotencia__startswith=f"agendada:{c.pk}:")
                      .filter(Q(situacao=EnvioEmail.Situacao.ENVIADO) | Q(tentativas__gte=MAX_TENTATIVAS))
                      .values_list("chave_idempotencia", flat=True))
        for ingresso in _ingressos(c, agora).select_related("sessao", "item__pedido__comprador"):
            if _chave(c, ingresso) in prontos:
                continue
            try:
                enviados += _enviar(c, ingresso) == EnvioEmail.Situacao.ENVIADO
            except Exception:  # noqa: BLE001 — um ingresso com problema não para os outros
                log.exception("agendada_falhou comunicacao=%s ingresso=%s", c.pk, ingresso.pk)
    return enviados
