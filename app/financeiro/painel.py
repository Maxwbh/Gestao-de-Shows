"""Financeiro › Recebimentos: resultado do evento (HU-080), recebimentos por pedido (HU-081)
e caixa antecipado dos kits (HU-182).

O dinheiro cai direto na conta da produtora pela Cobranca-API: não há repasse. O caixa mostra
sempre o **valor pago** pelos compradores (no cartão parcelado, com o acréscimo); taxas e
descontos do banco ficam no extrato, fora do sistema. Pedido com ingressos de vários eventos:
cada evento soma só os seus itens, e o acréscimo do cartão é dividido pelo valor de cada item.
"""
import io
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal
from zoneinfo import ZoneInfo

from django.db.models import Q

from comum import datas, planilha
from pedidos.models import ItemPedido, Pedido

from .models import ItemReembolso, Reembolso

ZERO = Decimal("0")
CENTAVO = Decimal("0.01")
P = Pedido.Situacao
PAGOS = [P.CONFIRMADO, P.PARCIALMENTE_REEMBOLSADO, P.REEMBOLSADO]
MEIOS = OrderedDict([("pix", "Pix"), ("cartao", "Cartão (link C6)"), ("dinheiro", "Bilheteria: dinheiro"),
                     ("cartao_pos", "Bilheteria: cartão na maquininha"), ("pix_pos", "Bilheteria: Pix na maquininha"),
                     ("zero", "Sem valor (R$ 0,00)")])
SITUACAO_PEDIDO = {P.AGUARDANDO_PAGAMENTO: "Aguardando pagamento", P.CONFIRMADO: "Pago", P.PARCIALMENTE_REEMBOLSADO:
                   "Parcialmente reembolsado", P.REEMBOLSADO: "Reembolsado"}


# Filtro de situação da lista e do CSV de Recebimentos (plano de UX, E1).
SITUACOES_FILTRO = ["Pago", "Aguardando pagamento", "Reembolso pendente", "Parcialmente reembolsado", "Reembolsado"]
SELOS = {"Pago": "pago", "Aguardando pagamento": "aguardando", "Reembolso pendente": "pendente"}


def brl(valor):
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def cpf(texto):
    """CPF completo, sem máscara de privacidade (prestação de contas da Lei Rouanet, HU-081)."""
    d = texto or ""
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}" if len(d) == 11 else d


@dataclass
class Periodo:
    de: object = None  # date
    ate: object = None  # date
    fuso: str = "America/Sao_Paulo"

    def intervalo(self):
        z = ZoneInfo(self.fuso)
        inicio = datetime.combine(self.de, time.min, tzinfo=z) if self.de else None
        fim = datetime.combine(self.ate + timedelta(days=1), time.min, tzinfo=z) if self.ate else None
        return inicio, fim

    def filtro(self, campo):
        inicio, fim = self.intervalo()
        q = Q()
        if inicio:
            q &= Q(**{f"{campo}__gte": inicio})
        if fim:
            q &= Q(**{f"{campo}__lt": fim})
        return q

    @property
    def texto(self):
        if self.de and self.ate:
            return f"de {datas.exibir_data(self.de)} a {datas.exibir_data(self.ate)}"
        if self.de:
            return f"a partir de {datas.exibir_data(self.de)}"
        if self.ate:
            return f"até {datas.exibir_data(self.ate)}"
        return "desde a abertura"


def do_evento(evento, prefixo=""):
    return Q(**{f"{prefixo}sessao__evento_local__evento": evento}) | Q(**{f"{prefixo}kit__evento": evento})


def _cobranca(pedido):
    pagas = [c for c in pedido.cobrancas.all() if c.situacao == "paga"]
    return pagas[-1] if pagas else None


def meio(pedido):
    if pedido.total <= 0:
        return "zero"
    if pedido.origem == Pedido.Origem.BILHETERIA:
        return pedido.meio_pagamento if pedido.meio_pagamento in MEIOS else "dinheiro"
    c = _cobranca(pedido)
    return c.meio if c and c.meio in MEIOS else "pix"


def meio_texto(pedido):
    if pedido.origem == Pedido.Origem.SEM_COBRANCA:
        return "Sem cobrança (cortesia)"
    if pedido.total <= 0:
        return "Gratuito"
    if pedido.origem == Pedido.Origem.BILHETERIA:
        return MEIOS.get(pedido.meio_pagamento, "Bilheteria")
    c = _cobranca(pedido)
    if c and c.meio == "cartao":
        return f"Cartão {c.parcelas}x"
    return "Pix"


def acrescimo(item):
    """Parte do acréscimo do cartão que cabe a este item, pelo valor do item no pedido."""
    pedido = item.pedido
    c = _cobranca(pedido)
    if not c or not c.acrescimo or pedido.total <= 0:
        return ZERO
    return (c.acrescimo * item.valor_final / pedido.total).quantize(CENTAVO, ROUND_HALF_UP)


def categoria(item):
    """Inteira, Meia-entrada (pelo tipo de entrada), Cupom de kit, Cortesia ou Kits."""
    if item.tipo == ItemPedido.Tipo.KIT:
        return "Kits (cupons vendidos)"
    usos = [u for u in item.usos_cupom.all() if u.situacao != "devolvido"]
    origens = {u.cupom.origem for u in usos}
    if "kit" in origens:
        return "Cupom de kit"
    if "cortesia" in origens:
        return "Cupom de cortesia"
    nome = item.tipo_entrada.nome if item.tipo_entrada_id else "Ingresso"
    return f"{nome} (com cupom)" if usos else nome


def _itens(evento, periodo, situacoes=PAGOS):
    return (ItemPedido.objects.filter(do_evento(evento), pedido__situacao__in=situacoes)
            .filter(periodo.filtro("pedido__confirmado_em"))
            .select_related("pedido__comprador", "tipo_entrada", "kit")
            .prefetch_related("usos_cupom__cupom", "pedido__cobrancas").order_by("pedido_id", "pk"))


def _reembolsos(evento, periodo, situacoes=(Reembolso.Situacao.CONCLUIDO,)):
    campo = "reembolso__concluido_em" if list(situacoes) == [Reembolso.Situacao.CONCLUIDO] else "reembolso__criado_em"
    # Pedido em chargeback sai do caixa inteiro (HU-084): o reembolso de parte dele também sai.
    return (ItemReembolso.objects.filter(do_evento(evento, "item__"), reembolso__situacao__in=situacoes)
            .exclude(item__pedido__situacao=Pedido.Situacao.CHARGEBACK)
            .filter(periodo.filtro(campo)).select_related("reembolso", "item"))


def devolvido(ir):
    """Parte do item no valor que voltou de fato: o Pix Automático devolve só o que foi pago (teto do reembolso)."""
    r = ir.reembolso
    if r.valor >= ir.valor and not ir.item.tipo == ItemPedido.Tipo.KIT:
        return ir.valor
    soma = sum(r.itens.values_list("valor", flat=True), ZERO)
    if not soma or r.valor >= soma:
        return ir.valor
    return (ir.valor * r.valor / soma).quantize(Decimal("0.01"))


@dataclass
class Resultado:
    bruta: Decimal = ZERO
    descontos: Decimal = ZERO
    acrescimo: Decimal = ZERO
    pagos: Decimal = ZERO
    pagos_ingressos: Decimal = ZERO
    pagos_kits: Decimal = ZERO
    reembolsos: Decimal = ZERO
    reembolsos_n: int = 0
    pendentes: Decimal = ZERO
    pendentes_n: int = 0
    pedidos: int = 0
    ingressos: int = 0
    kits: int = 0
    por_meio: list = field(default_factory=list)
    por_tipo: list = field(default_factory=list)

    @property
    def valor_pago(self):
        return self.pagos - self.reembolsos


def resultado(evento, periodo):
    r = Resultado()
    meios = {m: {"chave": m, "rotulo": rot, "valor": ZERO, "pedidos": set(), "ingressos": 0, "kits": 0} for m, rot in MEIOS.items()}
    tipos = {}
    pedidos = set()
    for item in _itens(evento, periodo):
        extra = acrescimo(item)
        pago = item.valor_final + extra
        r.bruta += item.preco_unitario
        r.descontos += item.desconto
        r.acrescimo += extra
        r.pagos += pago
        kit = item.tipo == ItemPedido.Tipo.KIT
        if kit:
            r.pagos_kits += pago
            r.kits += 1
        else:
            r.pagos_ingressos += pago
            r.ingressos += 1
        pedidos.add(item.pedido_id)
        m = meios[meio(item.pedido)]
        m["valor"] += pago
        m["pedidos"].add(item.pedido_id)
        m["kits" if kit else "ingressos"] += 1
        cat = categoria(item)
        t = tipos.setdefault(cat, {"rotulo": cat, "valor": ZERO, "n": 0, "kit": kit, "descontos": ZERO})
        t["valor"] += pago
        t["n"] += 1
        t["descontos"] += item.desconto
    r.pedidos = len(pedidos)
    for ir in _reembolsos(evento, periodo):
        r.reembolsos += devolvido(ir)
    r.reembolsos_n = _reembolsos(evento, periodo).values("reembolso").distinct().count()
    from .reembolsos import ABERTOS

    abertos = _reembolsos(evento, Periodo(fuso=periodo.fuso), ABERTOS)
    r.pendentes = sum((devolvido(ir) for ir in abertos), ZERO)
    r.pendentes_n = abertos.values("reembolso").distinct().count()
    r.por_meio = [{**m, "pedidos": len(m["pedidos"])} for m in meios.values() if m["pedidos"]]
    r.por_tipo = sorted(tipos.values(), key=lambda t: (t["kit"], -t["n"]))
    return r


# --- Recebimentos por pedido (HU-081) ---

def pedidos(evento, periodo, situacao=""):
    """Uma linha por pedido com itens do evento: pagos e aguardando pagamento, mais recentes primeiro.

    situacao: um rótulo de SITUACOES_FILTRO (vazio = todas). Vale para a tela e para o CSV."""
    from .reembolsos import ABERTOS

    linhas = OrderedDict()
    pagos = Q(pedido__situacao__in=PAGOS) & periodo.filtro("pedido__confirmado_em")
    aguardando = Q(pedido__situacao=P.AGUARDANDO_PAGAMENTO) & periodo.filtro("pedido__criado_em")
    itens = (ItemPedido.objects.filter(do_evento(evento)).filter(pagos | aguardando)
             .select_related("pedido__comprador").prefetch_related("pedido__cobrancas")
             .order_by("-pedido__confirmado_em", "-pedido__criado_em", "pk"))
    for item in itens:
        p = item.pedido
        li = linhas.get(p.pk)
        if li is None:
            c = _cobranca(p)
            li = linhas[p.pk] = {"pedido": p, "numero": p.numero, "comprador": p.comprador.nome or p.comprador.email,
                                 "cpf": cpf(p.comprador.cpf), "meio": meio_texto(p),
                                 "pago_em": (c.pago_em if c and c.pago_em else p.confirmado_em), "valor": ZERO,
                                 "situacao": SITUACAO_PEDIDO.get(p.situacao, p.get_situacao_display())}
        li["valor"] += item.valor_final + acrescimo(item)
    abertos = set(Reembolso.objects.filter(pedido_id__in=linhas.keys(), situacao__in=ABERTOS).values_list("pedido_id", flat=True))
    for pk in abertos:
        linhas[pk]["situacao"] = "Reembolso pendente"
    saida = list(linhas.values())
    for li in saida:
        pago = li["pedido"].situacao != P.AGUARDANDO_PAGAMENTO
        li["pago_em_txt"] = datas.exibir(li["pago_em"], evento.fuso_horario) if pago else "—"
        li["pago_em_data"] = datas.exibir_data(li["pago_em"], evento.fuso_horario) if pago else "—"
        li["selo"] = SELOS.get(li["situacao"], "reembolsado")
    if situacao in SITUACOES_FILTRO:
        saida = [li for li in saida if li["situacao"] == situacao]
    return saida


def csv_pedidos(linhas):
    saida = io.StringIO()
    w = planilha.escritor(saida)
    w.writerow(["Pedido", "Comprador", "CPF", "Meio", "Data do pagamento", "Valor pago", "Situação"])
    for li in linhas:
        w.writerow([li["numero"], li["comprador"], li["cpf"], li["meio"], li["pago_em_txt"], _num(li["valor"]), li["situacao"]])
    return "\ufeff" + saida.getvalue()


def _num(valor):
    return f"{valor:.2f}".replace(".", ",")


# --- Caixa antecipado dos kits (HU-182) ---

def kits_por_data(evento, periodo):
    """Kits vendidos, valor pago e reembolsos por dia (fuso do evento), com o acumulado."""
    fuso = ZoneInfo(evento.fuso_horario)
    dias = {}
    for item in _itens(evento, periodo).filter(tipo=ItemPedido.Tipo.KIT):
        dia = item.pedido.confirmado_em.astimezone(fuso).date()
        d = dias.setdefault(dia, {"dia": dia, "kits": 0, "valor": ZERO, "reembolsos": ZERO})
        d["kits"] += 1
        d["valor"] += item.valor_final + acrescimo(item)
    for ir in _reembolsos(evento, periodo).filter(item__tipo=ItemPedido.Tipo.KIT):
        dia = ir.reembolso.concluido_em.astimezone(fuso).date()
        d = dias.setdefault(dia, {"dia": dia, "kits": 0, "valor": ZERO, "reembolsos": ZERO})
        d["reembolsos"] += devolvido(ir)
    acumulado = ZERO
    saida = []
    for dia in sorted(dias):
        d = dias[dia]
        acumulado += d["valor"] - d["reembolsos"]
        saida.append({**d, "liquido": d["valor"] - d["reembolsos"], "acumulado": acumulado, "dia_txt": datas.exibir_data(dia)})
    return saida


def csv_kits(linhas):
    saida = io.StringIO()
    w = planilha.escritor(saida)
    w.writerow(["Data", "Kits vendidos", "Valor pago", "Reembolsos", "Valor pago no dia", "Acumulado"])
    for d in linhas:
        w.writerow([d["dia_txt"], d["kits"], _num(d["valor"]), _num(d["reembolsos"]), _num(d["liquido"]), _num(d["acumulado"])])
    return "\ufeff" + saida.getvalue()


def publico_esperado(evento):
    """Usos de cupons disponíveis comparados à capacidade livre de cada sessão (só informação, nada é reservado)."""
    from comunicacao.avisos import cupons_de_kit_ilimitados, usos_de_cupons_disponiveis
    from eventos import publicacao
    from eventos.painel import ocupacao

    usos = usos_de_cupons_disponiveis(evento)
    sessoes = [{**li, "cabe": li["disponiveis"] >= usos} for li in ocupacao(publicacao._sessoes(evento))]
    return {"usos": usos, "ilimitados": cupons_de_kit_ilimitados(evento), "sessoes": sessoes}


def ultimo_pago(eventos):
    """Evento com o pagamento confirmado mais recente, para abrir Recebimentos num evento com vendas
    (2ª revisão de UX: abria no evento mais novo, sem vendas, mostrando R$ 0,00)."""
    melhor, quando = None, None
    for e in eventos:
        ultimo = (ItemPedido.objects.filter(do_evento(e), pedido__situacao__in=PAGOS)
                  .order_by("-pedido__confirmado_em").values_list("pedido__confirmado_em", flat=True).first())
        if ultimo and (quando is None or ultimo > quando):
            melhor, quando = e, ultimo
    return melhor


def consolidado(eventos, de=None, ate=None):
    """Valor pago de cada evento no mesmo período, e a soma: visão geral do Financeiro."""
    linhas = []
    for e in eventos:
        r = resultado(e, Periodo(de, ate, e.fuso_horario))
        linhas.append({"evento": e, "pagos": r.pagos, "reembolsos": r.reembolsos, "valor_pago": r.valor_pago, "pedidos": r.pedidos})
    total = sum((li["valor_pago"] for li in linhas), ZERO)
    return linhas, total
