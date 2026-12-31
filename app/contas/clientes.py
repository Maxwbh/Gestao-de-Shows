"""Clientes e pedidos (HU-175): localizar o comprador e resolver chamados.

Busca por nome, e-mail, CPF, nº do pedido ou nome/e-mail de participante. Na lista e na ficha o
contato aparece mascarado; "Revelar contato" mostra tudo e fica na auditoria. Ações da ficha:
reenviar ingresso ou cupons do kit (destinatário mascarado na mensagem), corrigir o nome do
participante até o check-in (com motivo) e abrir reembolso (fluxo da HU-082). O Produtor com
eventos liberados só vê clientes e pedidos desses eventos.
"""
import re
from uuid import uuid4

from django.db import transaction
from django.db.models import Count, Max, Q

from comum import datas
from contas.cpf import mascarar as mascarar_cpf
from contas.permissoes import eventos_visiveis
from eventos.models import Evento
from pedidos.models import Ingresso, ItemPedido, Pedido

from .equipe import auditar
from .models import Usuario

P = Pedido.Situacao
NAO_LISTADOS = [P.RESERVADO]  # carrinho em andamento não é chamado de cliente


class AcaoRecusada(Exception):
    pass


def mascarar_email(email):
    usuario, _, dominio = (email or "").partition("@")
    return f"{usuario[:1]}***@{dominio}" if dominio else ""


def mascarar_celular(celular):
    d = re.sub(r"\D", "", celular or "")
    return f"({d[:2]}) *****-{d[-4:]}" if len(d) >= 10 else ""


def _eventos(usuario):
    """Eventos que o membro vê, ou None quando vê todos."""
    visiveis = eventos_visiveis(usuario, Evento.objects.all())
    return None if visiveis.count() == Evento.objects.count() else visiveis


def pedidos_visiveis(usuario):
    qs = Pedido.objects.exclude(situacao__in=NAO_LISTADOS)
    eventos = _eventos(usuario)
    if eventos is not None:
        qs = qs.filter(Q(itens__sessao__evento_local__evento__in=eventos) | Q(itens__kit__evento__in=eventos)).distinct()
    return qs


def buscar(q, usuario):
    pedidos = pedidos_visiveis(usuario)
    clientes = Usuario.objects.filter(pk__in=pedidos.values("comprador_id"))
    q = (q or "").strip()[:120]
    if q:
        digitos = re.sub(r"\D", "", q.lstrip("#"))
        # Sem diferenciar acento: "joao" acha "João" (plano de UX, B1).
        filtro = Q(nome__unaccent__icontains=q) | Q(email__icontains=q)
        participantes = ItemPedido.objects.filter(Q(participante_nome__unaccent__icontains=q) | Q(participante_email__icontains=q))
        filtro |= Q(pk__in=pedidos.filter(pk__in=participantes.values("pedido_id")).values("comprador_id"))
        if digitos and len(digitos) >= 3:
            filtro |= Q(cpf__contains=digitos)
        if digitos:
            filtro |= Q(pk__in=pedidos.filter(numero=int(digitos[:18])).values("comprador_id"))
        clientes = clientes.filter(filtro)
    return clientes.annotate(
        n_pedidos=Count("pedidos", filter=~Q(pedidos__situacao__in=NAO_LISTADOS), distinct=True),
        ultimo=Max("pedidos__criado_em"),
    ).order_by("-ultimo", "pk")


def contato(cliente, revelado=False):
    if revelado:
        return {"email": cliente.email, "cpf": _cpf_formatado(cliente.cpf), "celular": _celular_formatado(cliente.celular)}
    return {"email": mascarar_email(cliente.email), "cpf": mascarar_cpf(cliente.cpf or ""),
            "celular": mascarar_celular(cliente.celular)}


def _cpf_formatado(cpf):
    return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}" if cpf and len(cpf) == 11 else ""


def _celular_formatado(c):
    return f"({c[:2]}) {c[2:-4]}-{c[-4:]}" if c and len(c) >= 10 else ""


def revelar(cliente, usuario):
    auditar(usuario, "cliente.revelar_contato", "usuario", cliente.pk)


def _evento_do_item(item):
    return item.kit.evento if item.kit_id else item.sessao.evento


def ficha(cliente, usuario):
    """Pedidos do cliente (os que o membro pode ver), com ingressos, kits e cupons."""
    from cupons.models import Cupom

    pedidos = (pedidos_visiveis(usuario).filter(comprador=cliente).order_by("-criado_em")
               .prefetch_related("itens__sessao__evento_local__evento", "itens__sessao__evento_local__local",
                                 "itens__tipo_entrada", "itens__kit__evento", "itens__ingresso", "aceites__versao__evento"))
    saida = []
    for p in pedidos:
        itens = list(p.itens.all())
        eventos = []
        for i in itens:
            e = _evento_do_item(i)
            if e not in eventos:
                eventos.append(e)
        ingressos = [i for i in itens if i.tipo == ItemPedido.Tipo.INGRESSO]
        kits = [i for i in itens if i.tipo == ItemPedido.Tipo.KIT]
        cupons = list(Cupom.objects.filter(kit_vendido__in=kits).select_related("kit_vendido__kit").order_by("pk")) if kits else []
        saida.append({"pedido": p, "eventos": eventos, "ingressos": ingressos, "kits": kits, "cupons": cupons,
                      "aceites": sorted(p.aceites.all(), key=lambda a: a.aceito_em),
                      "pago": p.situacao in (P.CONFIRMADO, P.PARCIALMENTE_REEMBOLSADO)})
    return saida


def consentimentos(cliente):
    return cliente.consentimentos.select_related("versao").order_by("-em")


def _ingresso(cliente, usuario, pk):
    i = (Ingresso.objects.filter(pk=pk, item__pedido__in=pedidos_visiveis(usuario).filter(comprador=cliente))
         .select_related("item__pedido", "sessao__evento_local__evento").first())
    if i is None:
        raise AcaoRecusada("Ingresso não encontrado neste cliente.")
    return i


def resumo_reenvio(cliente, usuario, acao, alvo):
    """O que vai sair e para quem, antes de confirmar (plano de UX, B1)."""
    if acao == "reenviar-ingresso":
        i = _ingresso(cliente, usuario, alvo)
        s = i.sessao
        return {"acao": acao, "alvo": i.pk, "titulo": f"Reenviar o ingresso {i.codigo_curto}?",
                "linhas": [f"Pedido #{i.item.pedido.numero}",
                           f"{s.evento_local.evento.nome} · {datas.exibir(s.inicio, s.evento_local.evento.fuso_horario)} · "
                           f"{s.evento_local.local.nome}",
                           f"Participante: {i.participante_nome}",
                           f"Para: {mascarar_email(i.participante_email)}"]}
    p = pedidos_visiveis(usuario).filter(comprador=cliente, pk=alvo if str(alvo).isdecimal() else 0).first()
    if p is None:
        raise AcaoRecusada("Pedido não encontrado neste cliente.")
    return {"acao": acao, "alvo": p.pk, "titulo": f"Reenviar os cupons do pedido #{p.numero}?",
            "linhas": [f"Pedido #{p.numero}", f"Para: {mascarar_email(cliente.email)}"]}


def reenviar_ingresso(cliente, usuario, pk):
    from pedidos import emissao

    i = _ingresso(cliente, usuario, pk)
    if i.situacao != Ingresso.Situacao.DISPONIVEL:
        raise AcaoRecusada("Só ingresso disponível pode ser reenviado.")
    situacao = emissao.enviar(i.pk, chave=f"reenvio:{uuid4().hex}")
    auditar(usuario, "cliente.reenviar_ingresso", "ingresso", i.codigo_curto,
            depois={"para": i.participante_email, "resultado": situacao})
    if situacao != "enviado":
        raise AcaoRecusada(f"O envio para {mascarar_email(i.participante_email)} falhou e fica no log para nova tentativa.")
    return mascarar_email(i.participante_email)


def reenviar_cupons(cliente, usuario, pedido_pk):
    from kits.servicos import enviar_cupons

    p = pedidos_visiveis(usuario).filter(comprador=cliente, pk=pedido_pk, tipo=Pedido.Tipo.KITS).first()
    if p is None or p.situacao not in (P.CONFIRMADO, P.PARCIALMENTE_REEMBOLSADO):
        raise AcaoRecusada("Só os cupons de um kit pago podem ser reenviados.")
    ok = enviar_cupons(p.pk, reenvio=uuid4().hex)
    auditar(usuario, "cliente.reenviar_cupons", "pedido", p.numero, depois={"para": cliente.email, "resultado": bool(ok)})
    if not ok:
        raise AcaoRecusada(f"O envio para {mascarar_email(cliente.email)} falhou e fica no log para nova tentativa.")
    return mascarar_email(cliente.email)


def corrigir_nome(cliente, usuario, pk, nome, motivo):
    nome, motivo = " ".join((nome or "").split())[:150], (motivo or "").strip()[:500]
    erros = {}
    if len(nome) < 3:
        erros["nome"] = "Informe o nome do participante."
    if not motivo:
        erros["motivo"] = "Informe o motivo da correção."
    if erros:
        return erros
    with transaction.atomic():
        i = _ingresso(cliente, usuario, pk)
        i = Ingresso.objects.select_for_update().get(pk=i.pk)
        if i.situacao != Ingresso.Situacao.DISPONIVEL:
            raise AcaoRecusada("O nome só pode ser corrigido até o check-in, em ingresso disponível.")
        antes = i.participante_nome
        if antes == nome:
            return {}
        Ingresso.objects.filter(pk=i.pk).update(participante_nome=nome)
        ItemPedido.objects.filter(pk=i.item_id).update(participante_nome=nome)
        auditar(usuario, "cliente.corrigir_nome", "ingresso", i.codigo_curto, depois={"nome": nome}, antes={"nome": antes},
                motivo=motivo)
    return {}
