"""Bilheteria: venda presencial (HU-085).

A venda na porta usa as mesmas regras da compra no site: preço do ingresso e da meia, lugares da
sessão, quantidade por ingresso e máximo de meias (``pedidos.servicos.reservar_pedido``). O pedido
nasce confirmado, com origem ``bilheteria`` e o meio (dinheiro, cartão ou Pix na maquininha) em
``Pedido.meio_pagamento``: o dinheiro não passa pela Cobranca-API. Não há controle de caixa
(usuário, 21/12/2026): cada venda guarda o meio, e os totais por meio saem na tela e no
painel financeiro.

O ingresso já sai com a entrada registrada (``portaria.Entrada`` com origem ``bilhet``), pelo
leitor "Bilheteria" do evento. O e-mail do comprador é opcional: se vier, ele recebe os ingressos.
"""
from dataclasses import dataclass, field
from datetime import timedelta
from decimal import Decimal

from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.utils import timezone

from contas.permissoes import eventos_visiveis
from eventos.models import Evento, Sessao
from pedidos.carrinho import brl, preco
from pedidos.models import Ingresso, ItemPedido, Pedido

ZERO = Decimal("0")
MEIOS = {"dinheiro": "Dinheiro", "cartao_pos": "Cartão na maquininha", "pix_pos": "Pix na maquininha"}
ABERTOS = [Evento.Status.PUBLICADO, Evento.Status.VENDAS_ENCERRADAS]
# Sem término cadastrado, a bilheteria vende até 3 horas depois do início (quem chega atrasado).
DEPOIS_DO_INICIO = timedelta(hours=3)
LIMITE_POR_VENDA = 50
NOME_PADRAO = "Venda na bilheteria"
LEITOR = "bilheteria"
DESFAZER_EM = timedelta(minutes=15)


class VendaRecusada(Exception):
    pass


def fim_da_venda(sessao):
    return sessao.termino or sessao.inicio + DEPOIS_DO_INICIO


def sessoes(usuario, agora):
    """Sessões dos eventos que o usuário pode ver, ainda não encerradas, com os lugares livres."""
    eventos = eventos_visiveis(usuario, Evento.objects.filter(status__in=ABERTOS), "bilheteria")
    lista = [s for s in Sessao.objects.filter(evento_local__evento__in=eventos, ativa=True)
             .select_related("evento_local__evento", "evento_local__local").order_by("inicio") if fim_da_venda(s) > agora]
    for s in lista:
        s.livres = max(s.evento_local.capacidade - s.ocupados, 0)
    return lista


def sessao_a_venda(usuario, pk, agora):
    return next((s for s in sessoes(usuario, agora) if s.pk == pk), None)


def opcoes(sessao):
    """Linhas de venda: cada ingresso ativo do evento (inclusive os ocultos) com cada tipo de entrada aceito."""
    from ingressos.models import TipoIngresso

    linhas = []
    for t in TipoIngresso.objects.filter(evento=sessao.evento_local.evento, ativo=True).order_by("ordem", "pk"):
        for e in t.tipos_entrada.order_by("eh_meia_entrada", "nome"):
            valor = preco(t, e)
            if valor is not None:
                linhas.append({"campo": f"q-{t.pk}-{e.pk}", "ingresso": t, "entrada": e, "preco": valor, "preco_brl": brl(valor)})
    return linhas


@dataclass
class Leitura:
    itens: list = field(default_factory=list)  # (linha, quantidade)
    meio: str = ""
    nome: str = ""
    email: str = ""
    documento_meia: bool = False
    valores: dict = field(default_factory=dict)
    erros: dict = field(default_factory=dict)

    @property
    def quantidade(self):
        return sum(n for _, n in self.itens)

    @property
    def total(self):
        return sum((linha["preco"] * n for linha, n in self.itens), ZERO)

    @property
    def tem_meia(self):
        return any(linha["entrada"].eh_meia_entrada for linha, _ in self.itens)


def ler(post, linhas):
    d = Leitura(meio=post.get("meio", ""), nome=" ".join(post.get("nome", "").split())[:150],
                email=post.get("email", "").strip().lower(), documento_meia=post.get("documento_meia") == "1")
    for linha in linhas:
        texto = post.get(linha["campo"], "").strip()
        d.valores[linha["campo"]] = texto
        if not texto:
            continue
        if not texto.isdecimal() or int(texto) > LIMITE_POR_VENDA:
            d.erros[linha["campo"]] = f"De 0 a {LIMITE_POR_VENDA}"
            continue
        if int(texto):
            d.itens.append((linha, int(texto)))
    if not d.erros and not d.itens:
        d.erros["itens"] = "Escolha ao menos 1 ingresso"
    elif d.quantidade > LIMITE_POR_VENDA:
        d.erros["itens"] = f"Até {LIMITE_POR_VENDA} ingressos por venda"
    if d.total > 0 and d.meio not in MEIOS:
        d.erros["meio"] = "Escolha como a pessoa pagou"
    if d.email:
        try:
            validate_email(d.email)
        except Exception:  # noqa: BLE001
            d.erros["email"] = "E-mail inválido, ex.: nome@email.com.br"
    if d.tem_meia and not d.documento_meia:
        d.erros["documento_meia"] = "Confira o documento da meia-entrada antes de vender"
    return d


def _leitor(evento):
    from portaria.models import Leitor

    leitor, _ = Leitor.objects.get_or_create(evento=evento, identificador_aparelho=LEITOR, defaults={"nome": "Bilheteria"})
    return leitor


def chave_valida(texto):
    """Chave de envio do formulário (uuid em hex). Inválida = venda sem proteção contra repetição."""
    texto = (texto or "").strip().lower()
    return texto if len(texto) == 32 and all(c in "0123456789abcdef" for c in texto) else ""


def _ja_registrada(chave):
    """Pedido de uma venda já gravada com esta chave (duplo clique, reenvio depois de queda)."""
    from portaria.models import Entrada

    if not chave:
        return None
    entrada = Entrada.objects.filter(chave_leitura=f"bilh:{chave}:0").select_related("ingresso__item__pedido").first()
    return entrada.ingresso.item.pedido if entrada else None


def vender(sessao, leitura, operador, agora=None, chave=""):
    """Registra a venda: pedido confirmado, ingressos com a entrada feita. Levanta VendaRecusada.

    Com a chave do formulário, repetir o envio devolve a mesma venda (pedido.repetida = True):
    a chave entra na leitura da entrada, que é única no banco."""
    from eventos import publicacao
    from pedidos import servicos as ps
    from pedidos.compra import _novo_numero
    from pedidos.emissao import dados_novo_ingresso
    from portaria.checkin import novo_identificador
    from portaria.models import Entrada, Origem

    agora = agora or timezone.now()
    evento = sessao.evento_local.evento
    nome = leitura.nome or NOME_PADRAO
    email = leitura.email or operador.email
    itens = [ps.ItemCompra(sessao=sessao, tipo_ingresso=linha["ingresso"], tipo_entrada=linha["entrada"], preco=linha["preco"],
                           participante_nome=nome, participante_email=email)
             for linha, n in leitura.itens for _ in range(n)]
    chave = chave_valida(chave)
    for tentativa in range(3):
        anterior = _ja_registrada(chave)
        if anterior is not None:
            anterior.repetida = True
            return anterior
        try:
            with transaction.atomic():
                pedido = ps.reservar_pedido(operador, itens, _novo_numero(), agora)
                Pedido.objects.filter(pk=pedido.pk).update(
                    origem=Pedido.Origem.BILHETERIA, situacao=Pedido.Situacao.CONFIRMADO, confirmado_em=agora,
                    reserva_expira_em=agora, emitido_por=operador, meio_pagamento=leitura.meio if leitura.total > 0 else "")
                leitor = _leitor(evento)
                for i, item in enumerate(pedido.itens.select_related("tipo_entrada").order_by("pk")):
                    ingresso = Ingresso.objects.create(
                        item=item, sessao=sessao, participante_nome=nome, participante_email=email,
                        eh_meia=item.tipo_entrada.eh_meia_entrada, situacao=Ingresso.Situacao.USADO, emitido_em=agora,
                        **dados_novo_ingresso())
                    Entrada.objects.create(ingresso=ingresso, sessao=sessao, leitor=leitor, operador=operador,
                                           origem=Origem.BILHETERIA, documento_conferido=ingresso.eh_meia,
                                           chave_leitura=f"bilh:{chave}:{i}" if chave else novo_identificador())
                publicacao.auditar(operador, "bilheteria.venda", evento, {
                    "pedido": pedido.numero, "sessao": sessao.pk, "ingressos": len(itens), "total": str(leitura.total),
                    "meio": leitura.meio if leitura.total > 0 else "", "email_informado": bool(leitura.email)})
            break
        except IntegrityError:
            if tentativa == 2:
                raise
        except ps.MeiasEsgotadas:
            raise VendaRecusada("As meias desta sessão esgotaram. Venda como Inteira.") from None
        except ps.IngressoEsgotado:
            raise VendaRecusada("Este ingresso esgotou nesta sessão.") from None
        except ps.SemLugar:
            raise VendaRecusada("Não há lugares para todos esses ingressos nesta sessão.") from None
        except ps.LimitePorPedido as erro:
            raise VendaRecusada(f"{erro}. Divida em mais de uma venda.") from None
    if leitura.email:
        transaction.on_commit(lambda: _enviar(pedido.pk))
    pedido = Pedido.objects.get(pk=pedido.pk)
    pedido.repetida = False
    return pedido


def _enviar(pedido_id):
    from .tasks import enviar_ingressos

    try:
        enviar_ingressos.delay(pedido_id)
    except Exception:  # noqa: BLE001 — sem fila, a venda continua valendo; o e-mail é um extra
        import logging

        logging.getLogger(__name__).exception("fila_indisponivel bilheteria pedido=%s", pedido_id)


def enviar(pedido_id):
    from pedidos import emissao

    return sum(1 for pk in Ingresso.objects.filter(item__pedido_id=pedido_id).values_list("pk", flat=True)
               if emissao.enviar(pk, chave="bilheteria", aceitar_usado=True) == "enviado")


def vendas(sessao, operador=None):
    """Vendas da sessão, mais recentes primeiro, o total por meio e o de quem está vendendo (sem controle de caixa)."""
    pedidos = list(Pedido.objects.filter(origem=Pedido.Origem.BILHETERIA, itens__sessao=sessao).distinct()
                   .select_related("emitido_por").order_by("-confirmado_em", "-pk"))
    validos = [p for p in pedidos if p.situacao == Pedido.Situacao.CONFIRMADO]
    por_meio = []
    for chave, rotulo in [*MEIOS.items(), ("", "Sem valor")]:
        lista = [p for p in validos if (p.meio_pagamento or "") == chave]
        if lista:
            por_meio.append({"rotulo": rotulo, "vendas": len(lista), "valor": brl(sum((p.total for p in lista), ZERO))})
    n = {p.pk: c for p, c in ((p, p.itens.count()) for p in pedidos)}
    for p in pedidos:
        p.ingressos_n = n[p.pk]
        p.meio_txt = MEIOS.get(p.meio_pagamento, "Sem valor")
        p.total_txt = brl(p.total)
    meus = [p for p in validos if operador is not None and p.emitido_por_id == operador.pk]
    return {"lista": pedidos, "por_meio": por_meio, "ingressos": sum(n[p.pk] for p in validos),
            "total": brl(sum((p.total for p in validos), ZERO)),
            "meus": {"vendas": len(meus), "ingressos": sum(n[p.pk] for p in meus), "total": brl(sum((p.total for p in meus), ZERO))}}


def pode_desfazer(pedido, usuario, agora):
    """Corrigir erro de registro: Administrador e Produtor até o fim da venda; quem vendeu, por 15 minutos."""
    from contas.models import Perfil
    from contas.permissoes import perfis_de

    if pedido.origem != Pedido.Origem.BILHETERIA or pedido.situacao != Pedido.Situacao.CONFIRMADO:
        return False
    if perfis_de(usuario) & {Perfil.ADMINISTRADOR, Perfil.PRODUTOR}:
        return True
    return pedido.emitido_por_id == usuario.pk and agora - pedido.confirmado_em <= DESFAZER_EM


def desfazer(pedido, usuario, motivo, agora=None):
    """Cancela a venda registrada por engano: ingressos cancelados, entradas desfeitas, lugares de volta."""
    from eventos import publicacao
    from ingressos.models import EstoqueSessao
    from portaria.models import Entrada

    agora = agora or timezone.now()
    motivo = " ".join((motivo or "").split())
    if len(motivo) < 5:
        raise VendaRecusada("Informe o motivo (pelo menos 5 letras).")
    with transaction.atomic():
        if Pedido.objects.filter(pk=pedido.pk, situacao=Pedido.Situacao.CONFIRMADO, origem=Pedido.Origem.BILHETERIA).update(
                situacao=Pedido.Situacao.CANCELADO, cancelado_em=agora) != 1:
            raise VendaRecusada("Esta venda já foi desfeita.")
        evento = None
        for item in pedido.itens.filter(situacao=ItemPedido.Situacao.ATIVO).select_related("sessao__evento_local__evento"):
            evento = item.sessao.evento_local.evento
            ItemPedido.objects.filter(pk=item.pk).update(situacao=ItemPedido.Situacao.CANCELADO, atualizado_em=agora)
            Entrada.objects.filter(ingresso__item=item).delete()
            Ingresso.objects.filter(item=item).update(situacao=Ingresso.Situacao.CANCELADO, cancelado_em=agora, atualizado_em=agora)
            Sessao.objects.liberar_lugares(item.sessao_id, 1)
            EstoqueSessao.objects.liberar(item.tipo_ingresso_id, item.sessao_id, 1, int(item.conta_no_maximo_meias))
        publicacao.auditar(usuario, "bilheteria.desfazer", evento, {"pedido": pedido.numero, "motivo": motivo[:300],
                                                                     "total": str(pedido.total), "meio": pedido.meio_pagamento})
