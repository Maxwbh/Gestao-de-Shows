"""Compra do kit pelo comprador — K04 (HU-163, HU-164, HU-197).

- Página do evento: seção "Kits e pacotes" com o preço, os cupons e os usos, a janela
  de uso e a situação (à venda, esgotado, fora do período) em texto.
- Comprar: logado e com o e-mail confirmado, escolhe a quantidade (até o estoque) e
  aceita as regras do kit; o pedido de kit fica reservado (o kit sai do estoque) pelo
  tempo de reserva e, gerado o Pix, pelo prazo para pagar. Vencido, volta ao estoque.
- 1 item do pedido por kit: cada kit gera os seus cupons na confirmação.
"""
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models import Count, F

from configuracoes.models import ContaRecebimento
from contas.models import Usuario
from cupons.models import Cupom
from eventos import publicacao
from eventos.models import JanelaVenda
from pedidos.models import ItemPedido, Pedido

from . import servicos as sv
from .models import Kit

LIMITE_POR_PEDIDO = 10


class CompraRecusada(Exception):
    """Motivo em texto para a tela de compra do kit."""


def _plural(n, um, varios):
    return f"{n} {um if n == 1 else varios}"


def _cupom_do_item(item):
    """'100% para 5 ingressos', 'R$ 20,00 por ingresso em 4 ingressos', 'desconto a definir para 10 ingressos'."""
    alvo = _plural(item.usos, "ingresso", "ingressos") if item.usos else "ingressos sem limite de usos"
    if item.tipo_desconto == "percentual":
        return f"{sv._pct(item.valor_desconto)} para {alvo}"
    if item.tipo_desconto == "valor_ingresso":
        return f"{sv.brl(item.valor_desconto)} de desconto por ingresso, para {alvo}"
    return f"desconto a definir para {alvo}"


def texto_cupons(kit):
    """'2 cupons: 100% para 5 ingressos + 20% para 10 ingressos'."""
    itens = list(kit.itens.all())
    return f"{_plural(len(itens), 'cupom', 'cupons')}: " + " + ".join(_cupom_do_item(i) for i in itens)


def abertura_ingressos(evento):
    """Data da abertura da venda de ingressos, quando é por data; senão ''."""
    j = publicacao.janela(evento, JanelaVenda.Tipo.INGRESSOS)
    if j and j.inicio and not j.estado_manual and j.modo == JanelaVenda.Modo.POR_DATA:
        return publicacao._dmh(j.inicio, evento)
    return ""


def uso_dos_cupons(evento, agora):
    if sv.venda_ingressos_aberta(evento, agora):
        return "até o fim das vendas (a venda de ingressos já está aberta)."
    data = abertura_ingressos(evento)
    inicio = f"de {data} (abertura da venda de ingressos)" if data else "da abertura da venda de ingressos"
    return f"{inicio} até o fim das vendas."


def disponiveis(kit):
    return max(kit.quantidade_disponivel - kit.ocupados, 0)


def limite(kit):
    return min(disponiveis(kit), LIMITE_POR_PEDIDO)


def cartao(kit, agora, inteira):
    """Dados do cartão do kit na vitrine de kits (HU-197)."""
    itens = list(kit.itens.all())
    venda, motivo = sv.a_venda(kit, agora)
    pendente = any(i.tipo_desconto == "a_definir" for i in itens)
    usos = [i.usos for i in itens]
    gratis = sum(i.usos or 0 for i in itens if i.tipo_desconto == "percentual" and i.valor_desconto == 100)
    return {
        "kit": kit, "preco": sv.brl(kit.preco), "cupons": texto_cupons(kit), "a_venda": venda, "motivo": motivo,
        "pendente": pendente, "restam": disponiveis(kit), "n_cupons": len(itens),
        "usos": None if None in usos else sum(usos), "gratis": gratis,
        "economia": economia_publica(itens, inteira),
        "abertura": abertura_ingressos(kit.evento),
    }


def cartoes(evento, agora):
    """Kits ativos e não pausados do evento, na ordem do cadastro."""
    kits = Kit.objects.filter(evento=evento, ativo=True, pausado=False).prefetch_related("itens").order_by("pk")
    inteira = sv.preco_inteira(evento)
    return [cartao(k, agora, inteira) for k in kits]


def economia_publica(itens, inteira):
    """"Até R$ X em descontos nos ingressos" do cartão público: só um valor maior que zero.

    É o desconto bruto, sem tirar o preço do kit; por isso o texto não fala em "economize" (2ª revisão de UX).

    Teste como comprador (30/12/2026): o cartão mostrava "Economize até R$ 0,00" em evento de entrada
    gratuita e "Economize até Sem limite: Cupom 1 é ilimitado" (texto do painel) em kit com cupom ilimitado."""
    if not inteira:
        return None
    texto = sv.desconto_maximo([(i.tipo_desconto, i.valor_desconto, i.usos) for i in itens], inteira)
    return texto if texto and texto.startswith("R$") and texto != sv.brl(Decimal("0")) else None


def pix_disponivel():
    conta = ContaRecebimento.objects.filter(pk=1).first()
    return bool(conta and conta.situacao == ContaRecebimento.Situacao.CONECTADA and conta.kits_pix)


def ler_quantidade(texto, kit):
    try:
        n = int(texto)
    except (TypeError, ValueError):
        raise CompraRecusada("Informe a quantidade de kits.") from None
    if n < 1:
        raise CompraRecusada("Escolha pelo menos 1 kit.")
    if n > limite(kit):
        raise CompraRecusada(f"Até {_plural(limite(kit), 'kit', 'kits')} neste pedido.")
    return n


@dataclass
class Resumo:
    quantidade: int
    total: str
    cupons: int


def resumo(kit, quantidade):
    return Resumo(quantidade, sv.brl(kit.preco * quantidade), kit.itens.count() * quantidade)


def reservar(usuario, kit, quantidade, aceite, agora):
    """Pedido de kit reservado: o estoque sai na hora, as regras ficam aceitas. Levanta CompraRecusada."""
    from pedidos.compra import _novo_numero, prazos

    if usuario.email_confirmado_em is None:
        raise CompraRecusada(f"Confirme seu e-mail para continuar. Enviamos o link para {usuario.email}.")
    venda, motivo = sv.a_venda(kit, agora)
    if not venda:
        raise CompraRecusada(f"{kit.nome}: {motivo.lower() if motivo else 'fora de venda'}.")
    if not pix_disponivel():
        raise CompraRecusada("Pagamento indisponível no momento. Tente mais tarde.")
    if not aceite:
        raise CompraRecusada("Marque o aceite das regras do kit para pagar.")
    reserva, _ = prazos()
    total = kit.preco * quantidade
    for tentativa in range(3):
        try:
            with transaction.atomic():
                # Clique duplo em Pagar: o segundo espera o primeiro e segue no pedido que ele criou.
                list(Usuario.objects.select_for_update().filter(pk=usuario.pk).values_list("pk", flat=True))
                recente = (Pedido.objects.filter(comprador=usuario, tipo=Pedido.Tipo.KITS, situacao=Pedido.Situacao.RESERVADO,
                                                 criado_em__gte=agora - timedelta(minutes=2), itens__kit=kit)
                           .annotate(n=Count("itens")).filter(n=quantidade).order_by("-pk").first())
                if recente is not None:
                    return recente
                if not Kit.objects.filter(pk=kit.pk, ocupados__lte=F("quantidade_disponivel") - quantidade).update(
                        ocupados=F("ocupados") + quantidade):
                    raise CompraRecusada(f"Restam {_plural(disponiveis(Kit.objects.get(pk=kit.pk)), 'kit', 'kits')}. "
                                         "Diminua a quantidade.")
                pedido = Pedido.objects.create(
                    numero=_novo_numero(), tipo=Pedido.Tipo.KITS, comprador=usuario, reserva_expira_em=agora + reserva,
                    subtotal=total, total=total, regras_kit_aceitas_em=agora,
                )
                ItemPedido.objects.bulk_create([
                    ItemPedido(pedido=pedido, tipo=ItemPedido.Tipo.KIT, kit=kit, preco_unitario=kit.preco,
                               valor_final=kit.preco)
                    for _ in range(quantidade)
                ])
            return pedido
        except IntegrityError:
            if tentativa == 2:
                raise
    return None


def itens_do_pedido(pedido):
    """[(kit, quantidade, subtotal em texto)] agrupados por kit."""
    grupos = {}
    for item in pedido.itens.filter(tipo=ItemPedido.Tipo.KIT).select_related("kit__evento").order_by("pk"):
        kit, n, soma = grupos.get(item.kit_id, (item.kit, 0, 0))
        grupos[item.kit_id] = (kit, n + 1, soma + item.valor_final)
    return [(kit, n, sv.brl(soma)) for kit, n, soma in grupos.values()]


def evento_do_pedido(pedido):
    item = pedido.itens.filter(tipo=ItemPedido.Tipo.KIT).select_related("kit__evento").first()
    return item.kit.evento if item else None


# --- Meus kits (HU-164) ---

def situacao_cupom(c):
    if c.situacao == Cupom.Situacao.DESCONTO_A_DEFINIR:
        return "Desconto a definir"
    if c.situacao != Cupom.Situacao.ATIVO:
        return c.get_situacao_display().split(" (")[0]
    if c.limite_usos is not None and c.usos_feitos >= c.limite_usos:
        return "Esgotado"
    return "Disponível"


def desconto_cupom(c):
    if c.situacao == Cupom.Situacao.DESCONTO_A_DEFINIR:
        return "desconto a definir"
    return sv._pct(c.valor_desconto) if c.tipo_desconto == "percentual" else f"{sv.brl(c.valor_desconto)} por ingresso"


def meus_kits(usuario, agora):
    """Kits pagos ou emitidos para o titular, com os cupons e os usos."""
    pedidos = (Pedido.objects.filter(comprador=usuario, tipo=Pedido.Tipo.KITS, situacao__in=sv.PAGOS)
               .order_by("-confirmado_em", "-pk")[:50])
    saida = []
    for p in pedidos:
        for item in p.itens.filter(tipo=ItemPedido.Tipo.KIT).select_related("kit__evento").order_by("pk"):
            evento = item.kit.evento
            aberta = sv.venda_ingressos_aberta(evento, agora)
            cupons = []
            for c in Cupom.objects.filter(kit_vendido=item).select_related("substituido_por").order_by("pk"):
                situacao = situacao_cupom(c)
                # 3.1ª revisão de UX: primeiro o que ainda dá para usar; o histórico vem em segundo plano.
                usados = f"{c.usos_feitos} usado{'s' if c.usos_feitos != 1 else ''}"
                if c.substituido_por_id:
                    situacao = f"Substituído por {c.substituido_por.codigo}"
                    usos, historico = usados, ""
                elif c.limite_usos is not None:
                    livres = max(c.limite_usos - c.usos_feitos, 0)
                    usos = (f"{livres} uso{'s' if livres != 1 else ''} disponíve{'is' if livres != 1 else 'l'}"
                            if livres else "Nenhum uso disponível")
                    historico = f"{c.usos_feitos} de {c.limite_usos} usados"
                else:
                    usos, historico = "Usos ilimitados", usados
                cupons.append({
                    "cupom": c, "desconto": desconto_cupom(c), "situacao": situacao, "usos": usos, "historico": historico,
                    "restam": None if c.limite_usos is None else max(c.limite_usos - c.usos_feitos, 0),
                    "usar": aberta and situacao == "Disponível",
                })
            from financeiro import reembolsos

            em_reembolso = item.pk in reembolsos._em_reembolso(p)
            sem_cobranca = p.origem == Pedido.Origem.SEM_COBRANCA
            from pagamentos import pix_automatico

            saida.append({"pedido": p, "item": item, "kit": item.kit, "evento": evento, "cupons": cupons,
                          "parcelamento": pix_automatico.resumo(p),
                          "aberta": aberta, "abertura": abertura_ingressos(evento), "sem_cobranca": sem_cobranca,
                          "em_reembolso": em_reembolso,
                          # Cancelar só o kit pago, inteiro e sem nenhum uso dos cupons (HU-063, HU-082).
                          "cancelavel": not sem_cobranca and not em_reembolso and item.situacao == "ativo"
                          and not reembolsos.kit_usado(item)})
    return saida


def pendentes(usuario):
    """Pedidos de kit aguardando pagamento ou reservados (para voltar a pagar)."""
    return list(Pedido.objects.filter(comprador=usuario, tipo=Pedido.Tipo.KITS,
                                      situacao__in=[Pedido.Situacao.RESERVADO, Pedido.Situacao.AGUARDANDO_PAGAMENTO])
                .order_by("-pk"))
