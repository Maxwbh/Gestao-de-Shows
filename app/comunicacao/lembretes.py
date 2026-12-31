"""E-mails do pagamento e lembrete dos usos do kit (HU-173, HU-053, HU-164).

- Aguardando pagamento: quando o Pix (ou o link do cartão) é gerado, o comprador recebe o link
  para voltar ao pagamento, com o horário-limite. Uma vez por pedido.
- Pix expirado: quando o pedido com Pix gerado expira sem pagamento, os lugares voltam à venda e
  o comprador recebe o link do evento para comprar de novo. Uma vez por pedido.
- Lembrete de usos restantes do kit: 7 e 1 dia antes do fim das vendas de ingressos, para os
  titulares de cupom de kit que ainda têm usos (beat de hora em hora). Uma vez por cupom e prazo.
- Desconto de kit a definir (HU-162): 7 e 1 dia antes da abertura agendada da venda de ingressos, para a
  produtora, enquanto algum kit do evento tiver desconto a definir. Uma vez por evento, prazo e data agendada.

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
    "nome": "Aguardando pagamento", "assunto": "Pagamento pendente · {itens_curto} · #{pedido}",
    "corpo": ("Olá, {nome}. Aguardamos a confirmação do pagamento.\n\nPague até: {validade}\nTotal do pedido: {total}\n\n"
              "{itens}\n\nConsultar pagamento: {link}\n\nSe você já pagou, confira o pedido antes de fazer outro pagamento.\n\n"
              "{depois}\n\n{contato}\n"),
}
MODELO_PIX_EXPIRADO = {
    "nome": "Pix expirado", "assunto": "Prazo do Pix encerrado · #{pedido}",
    "corpo": ("Olá, {nome}. O prazo do Pix terminou e ainda não recebemos a confirmação do pagamento.\n\n{itens}\n\n"
              "Total do pedido: {total}\n\nO valor saiu da sua conta? Confira o pedido antes de tentar pagar de novo. "
              "Pagamento que chega depois do prazo não se perde: se ainda houver lugar, a compra é concluída e você "
              "recebe por e-mail; se não houver, o valor é devolvido.\n\nConsultar pedido: {link}\n\n{proximo}\n\n{contato}\n"),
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
MODELO_DESCONTO_PENDENTE = {
    "nome": "Lembrete de desconto de kit a definir", "assunto": "{evento}: defina o desconto dos kits antes de {abertura}",
    "corpo": ("A venda de ingressos de {evento} está agendada para {abertura} (faltam {dias} dia(s)), mas ainda há "
              "desconto a definir nos kits:\n{cupons}\n\nEnquanto o desconto não for definido, a venda de ingressos não "
              "abre, nem na data agendada.\n\nDefinir o desconto: {link}\n"),
}
PRAZOS_KIT = (7, 1)  # dias antes do fim das vendas
PRAZOS_DESCONTO = (7, 1)  # dias antes da abertura agendada da venda de ingressos (HU-162)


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


def _por_evento(pedido):
    por_evento = {}
    for i in pedido.itens.filter(tipo="ingresso").select_related("sessao__evento_local__evento").order_by("pk"):
        nome = i.sessao.evento.nome
        por_evento[nome] = por_evento.get(nome, 0) + 1
    return por_evento


def _n(q, um, varios):
    return f"{q} {um if q == 1 else varios}"


def _compra(pedido):
    """O pedido inteiro, não só o 1º item: kit, ou ingressos por evento, e o total."""
    from kits.servicos import brl

    total = f" · {brl(pedido.total)}" if pedido.total else ""
    return f"{_itens_curto(pedido)}{total}"


def _itens_curto(pedido):
    """Para o assunto: 'Kit Mostra Expressar', '2 kits' ou '5 ingressos'."""
    from pedidos.models import Pedido

    if pedido.tipo == Pedido.Tipo.KITS:
        kits = list(pedido.itens.filter(tipo="kit").select_related("kit").order_by("pk"))
        return kits[0].kit.nome if len(kits) == 1 else _n(len(kits), "kit", "kits")
    return _n(sum(_por_evento(pedido).values()), "ingresso", "ingressos")


def _itens(pedido):
    """Uma linha por evento (ou por kit), para o corpo."""
    from pedidos.models import Pedido

    if pedido.tipo == Pedido.Tipo.KITS:
        return "\n".join(f"- {i.kit.nome} · {i.kit.evento.nome}"
                         for i in pedido.itens.filter(tipo="kit").select_related("kit__evento").order_by("pk"))
    return "\n".join(f"- {nome} · {_n(q, 'ingresso', 'ingressos')}" for nome, q in _por_evento(pedido).items())


def _valores(pedido, evento):
    from kits.servicos import brl
    from pedidos.emissao import contato

    return {"nome": (pedido.comprador.nome or pedido.comprador.email).split()[0], "evento": evento.nome,
            "pedido": pedido.numero, "link": _link_pagamento(pedido), "compra": _compra(pedido),
            "itens": _itens(pedido), "itens_curto": _itens_curto(pedido),
            "total": brl(pedido.total) if pedido.total else "sem custo", "contato": contato()}


def _compra_e_prazo(pedido, evento):
    """O que acontece depois do prazo: kit não reserva lugar."""
    from pedidos.models import Pedido

    if pedido.tipo == Pedido.Tipo.KITS:
        depois = ("Depois da confirmação, os cupons chegam por e-mail. Se o prazo terminar sem pagamento, o pedido é "
                  "cancelado e o kit volta à venda.")
    else:
        depois = "Se o prazo terminar sem pagamento, os lugares voltam à venda."
    return {"depois": depois}


def avisar_aguardando(pedido_id):
    from pedidos.models import Pedido

    pedido = Pedido.objects.select_related("comprador").get(pk=pedido_id)
    evento = _evento_do_pedido(pedido)
    if pedido.situacao != Pedido.Situacao.AGUARDANDO_PAGAMENTO or evento is None:
        return False
    valores = {**_valores(pedido, evento), "validade": _prazo(pedido, evento), **_compra_e_prazo(pedido, evento)}
    return _enviar(C.AGUARDANDO_PAGAMENTO, MODELO_AGUARDANDO, f"pedido:{pedido.pk}:aguardando", pedido.comprador.email,
                   valores, evento, pedido=pedido, usuario=pedido.comprador)


def avisar_pix_expirado(pedido_id):
    from pedidos.models import Pedido

    pedido = Pedido.objects.select_related("comprador").get(pk=pedido_id)
    evento = _evento_do_pedido(pedido)
    if pedido.situacao != Pedido.Situacao.EXPIRADO or evento is None:
        return False
    if pedido.tipo == Pedido.Tipo.KITS:
        proximo = "O kit voltou à venda. Se não houve débito, você pode fazer um novo pedido, conforme a disponibilidade."
    else:
        proximo = ("A reserva foi liberada. Se não houve débito, você pode tentar de novo pelo pedido, conforme a "
                   "disponibilidade.")
    valores = {**_valores(pedido, evento), "proximo": proximo}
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


def lembrar_desconto_pendente(agora=None):
    """Beat (HU-162): 7 e 1 dia antes da abertura agendada da venda de ingressos, avisa a produtora dos kits com
    desconto a definir. Sem desconto pendente, sem data agendada ou com a venda já aberta, não envia."""
    from configuracoes.models import Produtora
    from eventos.models import Evento, JanelaVenda
    from eventos.publicacao import kits_a_definir
    from kits.servicos import venda_ingressos_aberta

    agora = agora or timezone.now()
    produtora = Produtora.objects.first()
    enviados = 0
    janelas = JanelaVenda.objects.filter(
        tipo=JanelaVenda.Tipo.INGRESSOS, modo=JanelaVenda.Modo.POR_DATA, inicio__gt=agora,
        inicio__lte=agora + timedelta(days=PRAZOS_DESCONTO[0]), evento__status=Evento.Status.PUBLICADO,
    ).select_related("evento")
    for janela in janelas:
        evento = janela.evento
        kits = kits_a_definir(evento)
        if not kits or venda_ingressos_aberta(evento, agora):
            continue
        para = produtora.email_contato if produtora and produtora.email_contato else ""
        para = para or evento.criado_por.email  # sem e-mail de contato da produtora: quem criou o evento
        if not para:
            log.warning("desconto_pendente_sem_destino evento=%s", evento.pk)
            continue
        falta = janela.inicio - agora
        prazo = next(d for d in reversed(PRAZOS_DESCONTO) if falta <= timedelta(days=d))  # o menor que já venceu
        linhas = []
        for k in kits:
            numeros = [n for n, i in enumerate(k.itens.order_by("pk"), 1) if i.tipo_desconto == "a_definir"]
            linhas.append(f"- {k.nome}: cupom {', '.join(map(str, numeros))} com desconto a definir")
        valores = {"evento": evento.nome, "cupons": "\n".join(linhas),
                   "abertura": datas.exibir(janela.inicio, evento.fuso_horario), "dias": max(1, falta.days + (falta.seconds > 0)),
                   "link": settings.SITE_URL + reverse("eventos:kits", args=[evento.pk]) + "?situacao=pendente"}
        chave = f"kit:desconto_pendente:{evento.pk}:{prazo}d:{janela.inicio:%Y%m%d%H%M}"
        if EnvioEmail.objects.filter(chave_idempotencia=chave, situacao=EnvioEmail.Situacao.ENVIADO).exists():
            continue
        enviados += bool(_enviar(C.DESCONTO_PENDENTE, MODELO_DESCONTO_PENDENTE, chave, para, valores, evento))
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
