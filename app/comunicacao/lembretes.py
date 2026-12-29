"""E-mails do pagamento e lembrete dos usos do kit (HU-173, HU-053, HU-164).

- Aguardando pagamento: quando o Pix (ou o link do cartão) é gerado, o comprador recebe o link
  para voltar ao pagamento, com o horário-limite. Uma vez por pedido.
- Pix expirado: quando o pedido com Pix gerado expira sem pagamento, os lugares voltam à venda e
  o comprador recebe o link do evento para comprar de novo. Uma vez por pedido.
- Lembrete de usos restantes do kit: 7 e 1 dia antes do fim das vendas de ingressos, para os
  titulares de cupom de kit que ainda têm usos (beat de hora em hora). Uma vez por cupom e prazo.

Tudo vai para o log (EnvioEmail) com chave de idempotência; falha fica registrada.
"""
import logging
from datetime import timedelta

from django.conf import settings
from django.db.models import Max
from django.urls import reverse
from django.utils import timezone

from comum import datas

from .models import EnvioEmail, ModeloEmail

log = logging.getLogger(__name__)
C = ModeloEmail.Codigo
MODELO_AGUARDANDO = {
    "nome": "Aguardando pagamento", "assunto": "Pedido #{pedido}: falta pagar",
    "corpo": ("Olá, {nome}.\n\nSeu pedido #{pedido} ({compra}) aguarda o pagamento até {validade}.\n\n"
              "Para pagar ou ver o Pix de novo: {link}\n\n{depois}\n"),
}
MODELO_PIX_EXPIRADO = {
    "nome": "Pix expirado", "assunto": "Pedido #{pedido}: o Pix expirou",
    "corpo": ("Olá, {nome}.\n\nO Pix do pedido #{pedido} ({compra}) expirou sem confirmação do pagamento. "
              "Nada foi cobrado.\n\n{proximo}\n{link}\n\nSe o valor saiu da sua conta, confira o pedido pelo link "
              "antes de fazer outra compra.\n"),
}
MODELO_USOS_KIT = {
    "nome": "Lembrete de usos restantes do kit", "assunto": "{evento}: ainda restam usos no seu kit",
    "corpo": ("Olá, {nome}.\n\nVocê ainda tem {cupons_restantes} uso(s) nos cupons do seu kit:\n{cupons}\n\n"
              "A venda de ingressos termina em {fim_vendas}. Depois disso os cupons não valem mais.\n\n"
              "Comprar com o cupom: {link}\n"),
}
MODELO_PARCELA_ATRASO = {
    "nome": "Parcela do Pix Automático em atraso", "assunto": "Kit do {evento}: parcela {parcela} não foi paga",
    "corpo": ("Olá, {nome}.\n\nA parcela {parcela} de {valor} do Pix Automático do pedido #{pedido}, com vencimento em "
              "{vencimento}, não foi paga depois das tentativas do banco.\n\nOs cupons do kit que ainda têm usos estão "
              "suspensos até o pagamento. Ingressos já emitidos continuam válidos.\n\nPagar parcela com Pix: {link}\n"),
}
PRAZOS_KIT = (7, 1)  # dias antes do fim das vendas


def _enviar(codigo, padrao, chave, para, valores, evento, pedido=None, usuario=None):
    from kits.servicos import _enviar, _modelo

    return _enviar(_modelo(codigo, padrao), chave, para, valores, evento, pedido=pedido, usuario=usuario)


def _evento_do_pedido(pedido):
    item = pedido.itens.select_related("sessao__evento_local__evento", "kit__evento").order_by("pk").first()
    if item is None:
        return None
    return item.kit.evento if item.kit_id else item.sessao.evento


def _link_pagamento(pedido):
    from pedidos.models import Pedido

    nome = "pedidos:kit_pedido" if pedido.tipo == Pedido.Tipo.KITS else "pedidos:pagamento"
    return settings.SITE_URL + reverse(nome, args=[pedido.numero])


FUSOS = {"America/Sao_Paulo": "horário de Brasília"}


def _prazo(pedido, evento):
    fuso = evento.fuso_horario
    return f"{datas.exibir(pedido.pagamento_expira_em, fuso)} ({FUSOS.get(fuso, fuso)})"


def _compra(pedido):
    """O pedido inteiro, não só o 1º item: kit, ou ingressos por evento, e o total."""
    from kits.servicos import brl
    from pedidos.models import Pedido

    total = f" · {brl(pedido.total)}" if pedido.total else ""
    if pedido.tipo == Pedido.Tipo.KITS:
        itens = list(pedido.itens.filter(tipo="kit").select_related("kit__evento").order_by("pk"))
        nomes = itens[0].kit.nome if len(itens) == 1 else f"{len(itens)} kits"
        eventos = list(dict.fromkeys(i.kit.evento.nome for i in itens))
        return f"{nomes} · {' e '.join(eventos)}{total}"
    por_evento = {}
    for i in pedido.itens.filter(tipo="ingresso").select_related("sessao__evento_local__evento").order_by("pk"):
        nome = i.sessao.evento.nome
        por_evento[nome] = por_evento.get(nome, 0) + 1
    n = sum(por_evento.values())
    if len(por_evento) == 1:
        eventos = next(iter(por_evento))
    else:
        partes = [f"{nome} ({q})" for nome, q in por_evento.items()]
        eventos = ", ".join(partes[:-1]) + " e " + partes[-1]
    return f"{n} ingresso{'s' if n != 1 else ''} · {eventos}{total}"


def _compra_e_prazo(pedido, evento):
    """O que está sendo pago e o que acontece depois do prazo: kit não reserva lugar."""
    from pedidos.models import Pedido

    if pedido.tipo == Pedido.Tipo.KITS:
        depois = ("Depois desse horário, o pedido é cancelado e o kit volta à venda. Os cupons chegam por e-mail "
                  "assim que o pagamento for confirmado.")
    else:
        depois = "Seus lugares ficam reservados até esse horário. Depois dele, voltam à venda."
    return {"compra": _compra(pedido),
            "depois": depois + " Se você já pagou, confira o pedido pelo link antes de pagar de novo."}


def avisar_aguardando(pedido_id):
    from pedidos.models import Pedido

    pedido = Pedido.objects.select_related("comprador").get(pk=pedido_id)
    evento = _evento_do_pedido(pedido)
    if pedido.situacao != Pedido.Situacao.AGUARDANDO_PAGAMENTO or evento is None:
        return False
    valores = {"nome": pedido.comprador.nome or pedido.comprador.email, "evento": evento.nome, "pedido": pedido.numero,
               "link": _link_pagamento(pedido), "validade": _prazo(pedido, evento),
               **_compra_e_prazo(pedido, evento)}
    return _enviar(C.AGUARDANDO_PAGAMENTO, MODELO_AGUARDANDO, f"pedido:{pedido.pk}:aguardando", pedido.comprador.email,
                   valores, evento, pedido=pedido, usuario=pedido.comprador)


def avisar_pix_expirado(pedido_id):
    from pedidos.models import Pedido

    pedido = Pedido.objects.select_related("comprador").get(pk=pedido_id)
    evento = _evento_do_pedido(pedido)
    if pedido.situacao != Pedido.Situacao.EXPIRADO or evento is None:
        return False
    if pedido.tipo == Pedido.Tipo.KITS:
        proximo = "O kit voltou à venda. Para tentar de novo, confira se ainda há kits disponíveis e faça um novo pedido:"
    else:
        proximo = "Os lugares voltaram à venda. Pelo link abaixo você põe os ingressos de novo no carrinho, se ainda houver lugares:"
    valores = {"nome": pedido.comprador.nome or pedido.comprador.email, "evento": evento.nome, "pedido": pedido.numero,
               "link": _link_pagamento(pedido), "compra": _compra(pedido), "proximo": proximo}
    return _enviar(C.PIX_EXPIRADO, MODELO_PIX_EXPIRADO, f"pedido:{pedido.pk}:pix_expirado", pedido.comprador.email,
                   valores, evento, pedido=pedido, usuario=pedido.comprador)


def avisar_parcela_em_atraso(parcela_id):
    """HU-184: uma vez por parcela, com o link de Meus kits para pagar com Pix."""
    from pagamentos.models import ParcelaPix

    p = ParcelaPix.objects.select_related("recorrencia__pedido__comprador").get(pk=parcela_id)
    pedido = p.recorrencia.pedido
    evento = _evento_do_pedido(pedido)
    if p.situacao != ParcelaPix.Situacao.EM_ATRASO or evento is None:
        return False
    from pagamentos.pix_automatico import brl

    valores = {"nome": pedido.comprador.nome or pedido.comprador.email, "evento": evento.nome, "pedido": pedido.numero,
               "parcela": f"{p.numero}/{p.recorrencia.parcelas}", "valor": brl(p.valor),
               "vencimento": p.vencimento.strftime("%d/%m/%Y"), "link": settings.SITE_URL + reverse("pedidos:meus_kits")}
    return _enviar(C.PARCELA_EM_ATRASO, MODELO_PARCELA_ATRASO, f"parcela:{p.pk}:atraso", pedido.comprador.email,
                   valores, evento, pedido=pedido, usuario=pedido.comprador)


def fim_vendas(evento):
    """Fim da venda de ingressos: a data marcada ou, sem data, o início da última sessão."""
    from eventos.models import Sessao
    from pedidos.carrinho import fim_das_vendas

    return fim_das_vendas(evento) or Sessao.objects.filter(evento_local__evento=evento, ativa=True).aggregate(
        f=Max("inicio"))["f"]


def lembrar_usos_kit(agora=None):
    """Beat: 7 e 1 dia antes do fim das vendas, um e-mail por titular com os cupons que ainda têm usos."""
    from eventos.models import Evento
    from kits.servicos import venda_ingressos_aberta

    from .avisos import _com_usos, _cupons_de_kit

    agora = agora or timezone.now()
    enviados = 0
    for evento in Evento.objects.filter(status=Evento.Status.PUBLICADO):
        fim = fim_vendas(evento)
        if fim is None or fim <= agora or fim - agora > timedelta(days=PRAZOS_KIT[0]) or not venda_ingressos_aberta(evento, agora):
            continue
        prazo = next(d for d in reversed(PRAZOS_KIT) if fim - agora <= timedelta(days=d))  # o menor que já venceu
        cupons = _com_usos(_cupons_de_kit(evento)).filter(limite_usos__isnull=False, titular__isnull=False).select_related("titular")
        por_titular = {}
        for c in cupons.order_by("pk"):
            por_titular.setdefault(c.titular, []).append(c)
        for titular, lista in por_titular.items():
            restantes = sum(c.limite_usos - c.usos_feitos for c in lista)
            valores = {"nome": titular.nome or titular.email, "evento": evento.nome, "cupons_restantes": restantes,
                       "cupons": "\n".join(f"- {c.codigo}: {c.limite_usos - c.usos_feitos} uso(s)" for c in lista),
                       "fim_vendas": datas.exibir(fim, evento.fuso_horario),
                       "link": settings.SITE_URL + reverse("pagina_evento", args=[evento.slug]) + f"?cupom={lista[0].codigo}"}
            chave = f"kit:usos:{evento.pk}:{titular.pk}:{prazo}d:{fim:%Y%m%d%H%M}"
            if EnvioEmail.objects.filter(chave_idempotencia=chave, situacao=EnvioEmail.Situacao.ENVIADO).exists():
                continue
            enviados += bool(_enviar(C.LEMBRETE_USOS_KIT, MODELO_USOS_KIT, chave, titular.email, valores, evento, usuario=titular))
    return enviados


MAX_TENTATIVAS = 5
RETOMADOS = (C.CUPONS_DO_KIT, C.AGUARDANDO_PAGAMENTO, C.PIX_EXPIRADO, C.RESUMO_PEDIDO)


def retomar_transacionais(agora=None):
    """Varredura dos e-mails do pedido que falharam (cupons do kit, falta pagar, Pix expirado).

    Cada envio é refeito pela própria chave, com os dados atuais. O que não se aplica mais (pedido já pago,
    cupons já finalizados) é cancelado, para não voltar à fila."""
    from django.db.models import Q

    from kits.servicos import enviar_cupons

    agora = agora or timezone.now()
    parados = (EnvioEmail.objects.filter(
        Q(situacao=EnvioEmail.Situacao.FALHOU) | Q(situacao=EnvioEmail.Situacao.PENDENTE, criado_em__lte=agora - timedelta(minutes=2)),
        modelo__codigo__in=RETOMADOS, tentativas__lt=MAX_TENTATIVAS, pedido__isnull=False)
        .order_by("pk").values_list("pk", "modelo__codigo", "pedido_id", "chave_idempotencia", "tentativas")[:200])
    enviados = 0
    for pk, codigo, pedido_id, chave, tentativas in list(parados):
        if codigo == C.CUPONS_DO_KIT:
            enviar_cupons(pedido_id, reenvio=chave.split(":reenvio:", 1)[1] if ":reenvio:" in chave else "")
        elif codigo == C.RESUMO_PEDIDO:
            from pedidos.emissao import enviar_resumo

            enviar_resumo(pedido_id)
        elif codigo == C.AGUARDANDO_PAGAMENTO:
            avisar_aguardando(pedido_id)
        else:
            avisar_pix_expirado(pedido_id)
        envio = EnvioEmail.objects.get(pk=pk)
        if envio.situacao == EnvioEmail.Situacao.ENVIADO:
            enviados += 1
        elif envio.tentativas == tentativas:  # nada foi tentado: não se aplica mais
            EnvioEmail.objects.filter(pk=pk).exclude(situacao=EnvioEmail.Situacao.ENVIADO).update(
                situacao=EnvioEmail.Situacao.CANCELADO, erro="Não se aplica mais (pedido ou cupons mudaram).")
    return enviados
