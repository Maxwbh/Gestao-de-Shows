"""Borderô por sessão (HU-194): bilheteria e público de uma sessão ou do evento todo.

Só consulta: pedidos pagos, cupons, reembolsos e entradas da portaria.

- Ingressos válidos = itens de ingresso ativos em pedidos pagos. Cada linha agrupa
  tipo de ingresso, tipo de entrada (Inteira, meias), categoria (com cupom, cupom de
  kit, cortesia) e preço unitário.
- Valor pago = valor final + a parte do acréscimo do cartão parcelado (como em Recebimentos).
- Reembolsados = itens da sessão com reembolso concluído: o que foi pago e o que voltou.
- Resultado = tudo o que foi pago pelos ingressos da sessão − reembolsos concluídos.
  Taxas do Pix e do cartão ficam no extrato do banco: o sistema não as conhece.
- Público = entradas registradas na portaria (QR ou busca manual).
- Antes do fim da sessão (término ou, sem término, início + 4 h) o borderô é "Parcial".
"""
import csv
import io
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import timedelta
from decimal import Decimal

from comum import datas
from comum.cnpj import formatar as formatar_cnpj
from financeiro import painel as fin
from financeiro.models import ItemReembolso, Reembolso
from financeiro.reembolsos import ABERTOS
from pedidos.models import ItemPedido, Pedido
from portaria.models import Entrada, Origem

ZERO = Decimal("0")
PAGOS = [Pedido.Situacao.CONFIRMADO, Pedido.Situacao.PARCIALMENTE_REEMBOLSADO, Pedido.Situacao.REEMBOLSADO]
DURACAO_PADRAO = timedelta(hours=4)
brl = fin.brl


def fim_da_sessao(sessao):
    return sessao.termino or sessao.inicio + DURACAO_PADRAO


@dataclass
class Bordero:
    evento: object
    sessoes: list
    agora: object
    linhas: list = field(default_factory=list)
    cortesias: list = field(default_factory=list)
    capacidade: int = 0
    validos: int = 0
    meias: int = 0
    bruta: Decimal = ZERO
    descontos: Decimal = ZERO
    acrescimo: Decimal = ZERO
    pago_validos: Decimal = ZERO
    reembolsados_n: int = 0
    reembolsados_pago: Decimal = ZERO
    devolvido: Decimal = ZERO
    pendentes_n: int = 0
    presentes: int = 0
    presentes_qr: int = 0
    presentes_manual: int = 0
    primeira_entrada: object = None
    ultima_entrada: object = None

    @property
    def consolidado(self):
        return len(self.sessoes) > 1

    @property
    def parcial(self):
        return any(self.agora < fim_da_sessao(s) for s in self.sessoes)

    @property
    def resultado(self):
        return self.pago_validos + self.reembolsados_pago - self.devolvido

    @property
    def ausentes(self):
        return max(self.validos - self.presentes, 0)

    @property
    def ocupacao(self):
        return round(self.validos * 100 / self.capacidade, 1) if self.capacidade else 0

    def quando(self, dt):
        return datas.exibir(dt, self.evento.fuso_horario) if dt else "—"

    @property
    def titulo_sessao(self):
        if self.consolidado:
            return f"Todas as sessões ({len(self.sessoes)})"
        return f"Sessão de {self.quando(self.sessoes[0].inicio)}"

    @property
    def locais(self):
        vistos = OrderedDict()
        for s in self.sessoes:
            local = s.evento_local.local
            vistos[local.pk] = local
        return list(vistos.values())


def _rotulo(item):
    nome = item.tipo_ingresso.nome if item.tipo_ingresso_id else "Ingresso"
    return f"{nome} · {fin.categoria(item)}"


def _cupons(item):
    return [u.cupom for u in item.usos_cupom.all() if u.situacao != "devolvido"]


def calcular(evento, sessoes, agora):
    b = Bordero(evento=evento, sessoes=list(sessoes), agora=agora)
    b.capacidade = sum(s.evento_local.capacidade for s in b.sessoes)
    itens = (ItemPedido.objects.filter(tipo=ItemPedido.Tipo.INGRESSO, sessao__in=b.sessoes, pedido__situacao__in=PAGOS)
             .select_related("pedido", "tipo_ingresso", "tipo_entrada")
             .prefetch_related("usos_cupom__cupom", "pedido__cobrancas").order_by("tipo_ingresso__ordem", "pk"))
    linhas, cortesias = OrderedDict(), OrderedDict()
    for item in itens:
        pago = item.valor_final + fin.acrescimo(item)
        if item.situacao != ItemPedido.Situacao.ATIVO:
            continue
        b.validos += 1
        b.meias += 1 if item.tipo_entrada.eh_meia_entrada else 0
        b.bruta += item.preco_unitario
        b.descontos += item.desconto
        b.acrescimo += pago - item.valor_final
        b.pago_validos += pago
        chave = (_rotulo(item), item.preco_unitario)
        li = linhas.setdefault(chave, {"rotulo": chave[0], "preco": item.preco_unitario, "n": 0, "bruta": ZERO,
                                       "descontos": ZERO, "pago": ZERO})
        li["n"] += 1
        li["bruta"] += item.preco_unitario
        li["descontos"] += item.desconto
        li["pago"] += pago
        for cupom in _cupons(item):
            if cupom.origem == "cortesia":
                c = cortesias.setdefault(cupom.pk, {"codigo": cupom.codigo, "n": 0})
                c["n"] += 1
    # Reembolsos concluídos dos itens da sessão (o item fica cancelado ou reembolsado).
    concluidos = (ItemReembolso.objects.filter(item__sessao__in=b.sessoes, item__tipo=ItemPedido.Tipo.INGRESSO,
                                               reembolso__situacao=Reembolso.Situacao.CONCLUIDO)
                  .select_related("item__pedido").prefetch_related("item__pedido__cobrancas"))
    vistos = set()
    for ir in concluidos:
        b.devolvido += ir.valor
        if ir.item_id not in vistos:
            vistos.add(ir.item_id)
            b.reembolsados_n += 1
            b.reembolsados_pago += ir.item.valor_final + fin.acrescimo(ir.item)
    b.pendentes_n = (ItemReembolso.objects.filter(item__sessao__in=b.sessoes, reembolso__situacao__in=ABERTOS)
                     .values("item").distinct().count())
    b.linhas = list(linhas.values())
    b.cortesias = list(cortesias.values())
    entradas = Entrada.objects.filter(sessao__in=b.sessoes)
    b.presentes = entradas.count()
    b.presentes_qr = entradas.filter(origem=Origem.QR).count()
    b.presentes_manual = b.presentes - b.presentes_qr
    horas = entradas.order_by("registrada_em").values_list("registrada_em", flat=True)
    if b.presentes:
        b.primeira_entrada, b.ultima_entrada = horas.first(), horas.last()
    return b


def _num(valor):
    return f"{valor:.2f}".replace(".", ",")


def resumo(b):
    """Pares (rótulo, valor) do fechamento, iguais na tela, no PDF e no CSV."""
    return [
        ("Capacidade", str(b.capacidade)),
        ("Ingressos válidos", f"{b.validos} ({str(b.ocupacao).replace('.', ',')}% da capacidade) · "
                              f"{b.meias} meia{'s' if b.meias != 1 else ''}"),
        ("Receita bruta (preço de tabela)", brl(b.bruta)),
        ("Descontos de cupons", brl(b.descontos)),
        ("Acréscimo do cartão parcelado", brl(b.acrescimo)),
        ("Valor pago dos ingressos válidos", brl(b.pago_validos)),
        ("Ingressos reembolsados", f"{b.reembolsados_n} · pago {brl(b.reembolsados_pago)} · devolvido {brl(b.devolvido)}"),
        ("Resultado da bilheteria", brl(b.resultado)),
    ]


def publico(b):
    return [
        ("Público presente (check-in)", str(b.presentes)),
        ("Pelo QR / busca manual", f"{b.presentes_qr} / {b.presentes_manual}"),
        ("Ausentes", str(b.ausentes)),
        ("Primeira entrada", b.quando(b.primeira_entrada)),
        ("Última entrada", b.quando(b.ultima_entrada)),
    ]


def cabecalho(b, produtora):
    linhas = [("Evento", b.evento.nome), ("Sessão", b.titulo_sessao)]
    if b.consolidado:
        linhas.append(("Datas", ", ".join(b.quando(s.inicio) for s in b.sessoes)))
    linhas.append(("Local", "; ".join(_endereco(local) for local in b.locais)))
    if produtora:
        linhas.append(("Produtora", f"{produtora.razao_social} · CNPJ {formatar_cnpj(produtora.cnpj)}"))
    return linhas


def _endereco(local):
    partes = [local.nome]
    cidade = getattr(local, "cidade", "")
    if cidade:
        partes.append(f"{cidade}/{getattr(local, 'uf', '')}".rstrip("/"))
    return " - ".join(partes)


def texto_emissao(b, usuario, situacao=True):
    quem = getattr(usuario, "nome", "") or getattr(usuario, "email", "")
    texto = f"Emitido em {b.quando(b.agora)} por {quem}"
    return f"{'PARCIAL' if b.parcial else 'Final'} · {texto}" if situacao else texto


def csv_bordero(b, produtora, usuario):
    saida = io.StringIO()
    w = csv.writer(saida, delimiter=";")
    w.writerow(["Borderô", texto_emissao(b, usuario)])
    for rotulo, valor in cabecalho(b, produtora):
        w.writerow([rotulo, valor])
    w.writerow([])
    w.writerow(["Ingresso", "Preço unitário", "Quantidade", "Receita bruta", "Descontos", "Valor pago"])
    for li in b.linhas:
        w.writerow([li["rotulo"], _num(li["preco"]), li["n"], _num(li["bruta"]), _num(li["descontos"]), _num(li["pago"])])
    w.writerow(["Total", "", b.validos, _num(b.bruta), _num(b.descontos), _num(b.pago_validos)])
    w.writerow([])
    if b.cortesias:
        w.writerow(["Cortesias (cupom)", "Ingressos"])
        for c in b.cortesias:
            w.writerow([c["codigo"], c["n"]])
        w.writerow([])
    w.writerow(["Fechamento", ""])
    w.writerow(["Capacidade", b.capacidade])
    w.writerow(["Ingressos válidos", b.validos])
    w.writerow(["Meias-entradas", b.meias])
    w.writerow(["Receita bruta", _num(b.bruta)])
    w.writerow(["Descontos", _num(b.descontos)])
    w.writerow(["Acréscimo do cartão", _num(b.acrescimo)])
    w.writerow(["Valor pago dos válidos", _num(b.pago_validos)])
    w.writerow(["Ingressos reembolsados", b.reembolsados_n])
    w.writerow(["Pago pelos reembolsados", _num(b.reembolsados_pago)])
    w.writerow(["Devolvido", _num(b.devolvido)])
    w.writerow(["Resultado da bilheteria", _num(b.resultado)])
    w.writerow([])
    for rotulo, valor in publico(b):
        w.writerow([rotulo, valor])
    return "\ufeff" + saida.getvalue()


def pdf_bordero(b, produtora, usuario):
    """PDF em A4 para assinar: cabeçalho, ingressos, cortesias, fechamento, público e assinaturas."""
    from fpdf import FPDF

    from pedidos.emissao import _latin1 as t

    doc = FPDF(format="A4", unit="mm")
    doc.set_title(t(f"Borderô - {b.evento.nome}"))
    doc.set_author("Gestão de Shows")
    doc.set_auto_page_break(True, margin=15)
    doc.add_page()
    doc.set_font("Helvetica", "B", 16)
    doc.cell(0, 9, t("Borderô"), new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Helvetica", "B" if b.parcial else "", 9)
    doc.cell(0, 5, t(texto_emissao(b, usuario)), new_x="LMARGIN", new_y="NEXT")
    doc.ln(2)
    for rotulo, valor in cabecalho(b, produtora):
        doc.set_font("Helvetica", "B", 10)
        doc.cell(28, 6, t(rotulo))
        doc.set_font("Helvetica", "", 10)
        doc.multi_cell(0, 6, t(valor), new_x="LMARGIN", new_y="NEXT")
    doc.ln(3)
    larguras = (70, 24, 16, 26, 22, 26)
    cab = ("Ingresso", "Preço", "Qtde", "Bruta", "Descontos", "Valor pago")
    doc.set_font("Helvetica", "B", 9)
    doc.set_fill_color(235, 235, 235)
    for w, c in zip(larguras, cab, strict=True):
        doc.cell(w, 7, t(c), border=1, fill=True, align="L" if c == "Ingresso" else "R")
    doc.ln()
    doc.set_font("Helvetica", "", 9)
    for li in b.linhas:
        valores = (li["rotulo"], brl(li["preco"]), str(li["n"]), brl(li["bruta"]), brl(li["descontos"]), brl(li["pago"]))
        for i, (w, v) in enumerate(zip(larguras, valores, strict=True)):
            doc.cell(w, 6, t(v)[:48], border=1, align="L" if i == 0 else "R")
        doc.ln()
    if not b.linhas:
        doc.cell(sum(larguras), 6, t("Nenhum ingresso válido."), border=1)
        doc.ln()
    doc.set_font("Helvetica", "B", 9)
    total = ("Total", "", str(b.validos), brl(b.bruta), brl(b.descontos), brl(b.pago_validos))
    for i, (w, v) in enumerate(zip(larguras, total, strict=True)):
        doc.cell(w, 6, t(v), border=1, align="L" if i == 0 else "R")
    doc.ln(9)
    if b.cortesias:
        doc.set_font("Helvetica", "B", 10)
        doc.cell(0, 6, t("Cortesias (já incluídas nos válidos)"), new_x="LMARGIN", new_y="NEXT")
        doc.set_font("Helvetica", "", 9)
        for c in b.cortesias:
            doc.cell(0, 5, t(f"{c['codigo']}: {c['n']} ingresso{'s' if c['n'] != 1 else ''}"), new_x="LMARGIN", new_y="NEXT")
        doc.ln(3)
    for titulo, pares in (("Fechamento", resumo(b)), ("Público", publico(b))):
        doc.set_font("Helvetica", "B", 10)
        doc.cell(0, 6, t(titulo), new_x="LMARGIN", new_y="NEXT")
        for rotulo, valor in pares:
            doc.set_font("Helvetica", "", 9)
            doc.cell(70, 5, t(rotulo))
            doc.set_font("Helvetica", "B" if rotulo.startswith("Resultado") else "", 9)
            doc.cell(0, 5, t(valor), new_x="LMARGIN", new_y="NEXT")
        doc.ln(3)
    doc.set_font("Helvetica", "", 8)
    doc.multi_cell(0, 4, t("Valores pagos pelos compradores. Taxas do Pix e do cartão ficam no extrato do banco e não "
                           "aparecem aqui. Público = entradas registradas na portaria."), new_x="LMARGIN", new_y="NEXT")
    if b.pendentes_n:
        doc.multi_cell(0, 4, t(f"{b.pendentes_n} ingresso(s) com reembolso em andamento contam como válidos."),
                       new_x="LMARGIN", new_y="NEXT")
    if doc.get_y() > 250:
        doc.add_page()
    doc.ln(18)
    y = doc.get_y()
    for x, rotulo in ((15, "Produtora"), (110, "Responsável pelo local")):
        doc.line(x, y, x + 85, y)
        doc.set_xy(x, y + 1)
        doc.cell(85, 5, t(rotulo), align="C")
    return bytes(doc.output())
