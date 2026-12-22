"""Regras de incentivo (HU-190), evento incentivado (HU-191) e plano por cotas (HU-192).

O plano usa só o que o sistema já registra:
- base de cálculo = capacidade estimada de cada sessão (capacidade do evento no local);
- cota gratuita = ingressos pagos a R$ 0,00 com cortesia (cupom) daquela cota;
- cota com preço máximo = ingressos vendidos acima de zero e até o preço máximo;
- sessão exclusiva de uma cota conta inteira para ela e para nenhuma outra;
- meia de estudante = ingressos vendidos com o tipo de entrada da regra, sobre os vendidos (acima de zero);
- preço médio do inteiro = média do preço unitário das Inteiras vendidas (sem venda: dos preços cadastrados).
Os avisos não bloqueiam a venda.
"""
import io
import math
from dataclasses import dataclass, field
from datetime import timedelta
from decimal import Decimal

from django.core.files.storage import default_storage
from django.db import transaction

from comum import datas, planilha
from pedidos.carrinho import brl
from pedidos.models import ItemPedido, Pedido

from .models import CotaIncentivo, EventoIncentivado, Patrocinador, RegraIncentivo

ZERO = Decimal("0")
PAGOS = [Pedido.Situacao.CONFIRMADO, Pedido.Situacao.PARCIALMENTE_REEMBOLSADO, Pedido.Situacao.REEMBOLSADO]
PERTO_DO_FIM = timedelta(days=7)
AVISO_NORMA = "Confira os valores no texto oficial antes de usar."


def _dec(v):
    return None if v is None else str(v)


# --- Regra (HU-190) ---

def copia(regra):
    """Valores da regra guardados no evento na hora da marcação."""
    return {
        "id": regra.pk, "versao": regra.versao, "nome": regra.nome, "orgao": regra.orgao, "norma": regra.norma,
        "preco_medio_inteiro_max": _dec(regra.preco_medio_inteiro_max), "valor_por_pessoa_max": _dec(regra.valor_por_pessoa_max),
        "meia_estudante_min": _dec(regra.meia_estudante_min), "tipo_meia_estudante_id": regra.tipo_meia_estudante_id,
        "tipo_meia_estudante": regra.tipo_meia_estudante.nome if regra.tipo_meia_estudante_id else "",
        "acoes_formativas_pct": _dec(regra.acoes_formativas_pct), "acoes_formativas_min": regra.acoes_formativas_min,
        "acoes_formativas_max": regra.acoes_formativas_max, "prazo_prestacao_dias": regra.prazo_prestacao_dias,
        "guarda_anos": regra.guarda_anos, "texto_credito": regra.texto_credito, "exige_classificacao": regra.exige_classificacao,
        "cotas": [{"chave": c.chave, "nome": c.nome, "tipo": c.tipo, "limite": c.limite, "percentual": str(c.percentual),
                   "preco_maximo": _dec(c.preco_maximo), "sobra_para": c.sobra_para.chave if c.sobra_para_id else ""}
                  for c in regra.cotas.filter(ativa=True).select_related("sobra_para").order_by("ordem", "pk")],
        "marcas": [{"nome": m.nome, "imagem": m.imagem.name if m.imagem else "", "na_pagina": m.na_pagina,
                    "no_ingresso": m.no_ingresso, "nos_emails": m.nos_emails} for m in regra.marcas.all()],
    }


def cotas_do_evento(evento):
    inc = incentivo_de(evento)
    return inc.regra_copia["cotas"] if inc else []


def incentivo_de(evento):
    try:
        return evento.incentivo
    except EventoIncentivado.DoesNotExist:
        return None


# --- Evento incentivado (HU-191) ---

@dataclass
class Leitura:
    dados: dict
    erros: dict = field(default_factory=dict)
    patrocinadores: list = field(default_factory=list)

    @property
    def ok(self):
        return not self.erros


def ler(post, linhas_patrocinador=5):
    """Formulário da marcação: regra, projeto, proponente e até N patrocinadores."""
    from comum.cnpj import normalizar as normalizar_cnpj
    from comum.cnpj import valido as cnpj_valido
    from ingressos.servicos import ler_dinheiro as dinheiro

    d = {k: post.get(k, "").strip() for k in ("regra", "numero_projeto", "proponente")}
    r = Leitura(dados=d)
    regra = RegraIncentivo.objects.filter(pk=d["regra"] or 0, ativo=True).first() if d["regra"].isdecimal() else None
    if regra is None:
        r.erros["regra"] = "Escolha a regra de incentivo"
    r.dados["regra_obj"] = regra
    for n in range(linhas_patrocinador):
        nome = post.get(f"pat-nome-{n}", "").strip()
        cnpj = normalizar_cnpj(post.get(f"pat-cnpj-{n}", ""))
        valor_txt = post.get(f"pat-valor-{n}", "").strip()
        if not (nome or cnpj or valor_txt):
            continue
        linha = {"nome": nome, "cnpj": cnpj, "valor_txt": valor_txt, "valor": None, "erro": ""}
        if not nome:
            linha["erro"] = "Informe o nome do patrocinador"
        elif cnpj and not cnpj_valido(cnpj):
            linha["erro"] = "CNPJ inválido"
        else:
            valor = dinheiro(valor_txt)
            if valor_txt and (valor is None or valor <= 0):
                linha["erro"] = "Valor investido inválido"
            linha["valor"] = valor
        if linha["erro"]:
            r.erros[f"pat-{n}"] = linha["erro"]
        r.patrocinadores.append(linha)
    return r


@transaction.atomic
def salvar(evento, leitura, usuario):
    """Marca o evento como incentivado ou atualiza os dados. Trocar de regra refaz a cópia."""
    from eventos import publicacao

    regra = leitura.dados["regra_obj"]
    inc = incentivo_de(evento)
    novo = inc is None
    if novo:
        inc = EventoIncentivado(evento=evento, marcado_por=usuario)
    if novo or inc.regra_id != regra.pk:
        inc.regra, inc.regra_copia = regra, copia(regra)
    inc.numero_projeto = leitura.dados["numero_projeto"][:40]
    inc.proponente = leitura.dados["proponente"][:160]
    inc.save()
    inc.patrocinadores.all().delete()
    for p in leitura.patrocinadores:
        Patrocinador.objects.create(incentivado=inc, nome=p["nome"][:160], cnpj=p["cnpj"][:14], valor_investido=p["valor"])
    publicacao.auditar(usuario, "incentivo.marcar" if novo else "incentivo.alterar", evento,
                       depois={"regra": regra.nome, "projeto": inc.numero_projeto, "patrocinadores": len(leitura.patrocinadores)})
    return inc


def tem_vendas(evento):
    return ItemPedido.objects.filter(sessao__evento_local__evento=evento, pedido__situacao__in=PAGOS).exists()


@transaction.atomic
def desmarcar(evento, usuario):
    from cupons.models import Cupom
    from eventos import publicacao
    from eventos.models import Sessao

    inc = incentivo_de(evento)
    if inc is None:
        return
    antes = {"regra": inc.regra_copia["nome"], "projeto": inc.numero_projeto, "com_vendas": tem_vendas(evento)}
    inc.delete()
    Sessao.objects.filter(evento_local__evento=evento).update(cota_exclusiva="")
    Cupom.objects.filter(eventos=evento).update(cota_incentivo="")
    publicacao.auditar(usuario, "incentivo.desmarcar", evento, antes=antes)


def divulgacao(evento, onde):
    """Marcas e crédito da regra para ``onde`` (pagina, ingresso, emails). None se o evento não é incentivado."""
    inc = incentivo_de(evento)
    if inc is None:
        return None
    c = inc.regra_copia
    campo = {"pagina": "na_pagina", "ingresso": "no_ingresso", "emails": "nos_emails"}[onde]
    marcas = [{**m, "url": default_storage.url(m["imagem"]) if m["imagem"] else ""} for m in c["marcas"] if m[campo]]
    return {"texto": c["texto_credito"], "marcas": marcas, "projeto": inc.numero_projeto, "lei": c["nome"],
            "proponente": inc.proponente, "classificacao_destaque": c["exige_classificacao"]}


def texto_email(evento):
    d = divulgacao(evento, "emails")
    if not d:
        return ""
    partes = [d["texto"]] if d["texto"] else []
    if d["projeto"]:
        partes.append(f"Projeto {d['projeto']} · {d['lei']}")
    return ("\n" + "\n".join(partes) + "\n") if partes else ""


def pendencias(evento):
    """Avisos do checklist de publicação (HU-143) para o evento incentivado."""
    inc = incentivo_de(evento)
    if inc is None:
        return []
    faltas = []
    if not inc.numero_projeto:
        faltas.append("Incentivo: falta o número do projeto")
    sem_imagem = [m["nome"] for m in inc.regra_copia["marcas"] if not m["imagem"]]
    if sem_imagem:
        faltas.append("Incentivo: marca sem imagem na regra (" + ", ".join(sem_imagem) + ")")
    p = plano(evento)
    if not p.capacidade:
        faltas.append("Incentivo: o plano de distribuição precisa das sessões com capacidade")
    return faltas


# --- Plano de distribuição (HU-192) ---

@dataclass
class LinhaCota:
    chave: str
    nome: str
    tipo: str
    limite: str
    percentual: Decimal
    preco_maximo: Decimal | None
    meta: int = 0
    realizado: int = 0
    presentes: int = 0
    sobra_para: str = ""

    @property
    def ok(self):
        return self.realizado >= self.meta if self.limite == CotaIncentivo.Limite.MINIMO else self.realizado <= self.meta

    @property
    def regra_txt(self):
        base = f"{'mínimo' if self.limite == 'minimo' else 'até'} {self.percentual.normalize():f}%".replace(".", ",")
        if self.tipo == CotaIncentivo.Tipo.GRATUITA:
            return f"{base} grátis"
        return f"{base} com preço até {brl(self.preco_maximo)}"


@dataclass
class Plano:
    evento: object
    sessoes: list
    capacidade: int = 0
    vendidos: int = 0
    cotas: list = field(default_factory=list)
    meias_estudante: int = 0
    meia_min: Decimal | None = None
    preco_medio: Decimal | None = None
    preco_medio_max: Decimal | None = None
    preco_medio_vendas: bool = False
    patrocinadores: list = field(default_factory=list)
    por_sessao: list = field(default_factory=list)
    itens: list = field(default_factory=list)

    @property
    def meia_pct(self):
        return round(Decimal(self.meias_estudante) * 100 / self.vendidos, 1) if self.vendidos else Decimal("0")


def _cotas_de(c):
    return [LinhaCota(chave=x["chave"], nome=x["nome"], tipo=x["tipo"], limite=x["limite"], percentual=Decimal(x["percentual"]),
                      preco_maximo=Decimal(x["preco_maximo"]) if x["preco_maximo"] else None, sobra_para=x["sobra_para"])
            for x in c["cotas"]]


def _meta(cota, capacidade):
    bruto = cota.percentual * capacidade / 100
    return math.ceil(bruto) if cota.limite == CotaIncentivo.Limite.MINIMO else math.floor(bruto)


def _presente(item):
    from pedidos.models import Ingresso

    ingresso = getattr(item, "ingresso", None)
    return ingresso is not None and ingresso.situacao == Ingresso.Situacao.USADO


def _somar(linha, item):
    linha.realizado += 1
    if _presente(item):
        linha.presentes += 1


def _contar(itens, sessoes, cotas, c, lotes=None):
    """Soma o realizado (emitidos) e os presentes de cada cota, a meia de estudante e as Inteiras vendidas.

    ``lotes``: {pedido_id: cota} dos lotes de cortesia das entidades (HU-193)."""
    lotes = lotes or {}
    por_chave = {x.chave: x for x in cotas}
    exclusivas = {s.pk: s.cota_exclusiva for s in sessoes if s.cota_exclusiva in por_chave}
    meia_id = c.get("tipo_meia_estudante_id")
    meias, vendidos, inteiras = 0, 0, []
    tetos = sorted((x for x in cotas if x.tipo == CotaIncentivo.Tipo.PRECO_MAXIMO and x.preco_maximo is not None),
                   key=lambda x: x.preco_maximo)
    for item in itens:
        if item.sessao_id in exclusivas:
            _somar(por_chave[exclusivas[item.sessao_id]], item)
            continue
        if item.valor_final == 0:
            if lotes.get(item.pedido_id) in por_chave:
                _somar(por_chave[lotes[item.pedido_id]], item)
                continue
            cotas_do_item = {u.cupom.cota_incentivo for u in item.usos_cupom.all() if u.situacao != "devolvido"}
            for chave in cotas_do_item:
                if chave in por_chave and por_chave[chave].tipo == CotaIncentivo.Tipo.GRATUITA:
                    _somar(por_chave[chave], item)
                    break
            continue
        vendidos += 1
        if meia_id and item.tipo_entrada_id == meia_id:
            meias += 1
        if item.tipo_entrada_id and not item.tipo_entrada.eh_meia_entrada:
            inteiras.append(item.preco_unitario)
        # Um ingresso conta numa cota de preço só: a de teto mais baixo que ainda falta, senão a de teto mais baixo.
        cabe = [x for x in tetos if item.valor_final <= x.preco_maximo]
        if cabe:
            _somar(next((x for x in cabe if getattr(x, "meta", None) is None or x.realizado < x.meta), cabe[0]), item)
    return meias, vendidos, inteiras


def plano(evento, sessao=None):
    """Plano do evento (ou de uma sessão): meta × realizado por cota, meia de estudante e preço médio."""
    from eventos.models import Sessao
    from ingressos.models import TipoIngresso

    inc = incentivo_de(evento)
    c = inc.regra_copia if inc else {"cotas": [], "marcas": []}
    todas = list(Sessao.objects.filter(evento_local__evento=evento, ativa=True).select_related("evento_local__local")
                 .order_by("inicio"))
    sessoes = [s for s in todas if sessao is None or s.pk == sessao.pk]
    p = Plano(evento=evento, sessoes=sessoes, cotas=_cotas_de(c))
    p.capacidade = sum(s.evento_local.capacidade for s in sessoes)
    for x in p.cotas:
        x.meta = _meta(x, p.capacidade)
    itens = list(ItemPedido.objects.filter(tipo=ItemPedido.Tipo.INGRESSO, situacao=ItemPedido.Situacao.ATIVO,
                                           sessao__in=sessoes, pedido__situacao__in=PAGOS)
                 .select_related("tipo_entrada", "ingresso").prefetch_related("usos_cupom__cupom"))
    from .entidades import cota_dos_lotes

    p.itens = itens
    p.meias_estudante, p.vendidos, inteiras = _contar(itens, sessoes, p.cotas, c, cota_dos_lotes(evento))
    p.meia_min = Decimal(c["meia_estudante_min"]) if c.get("meia_estudante_min") else None
    p.preco_medio_max = Decimal(c["preco_medio_inteiro_max"]) if c.get("preco_medio_inteiro_max") else None
    if inteiras:
        p.preco_medio, p.preco_medio_vendas = (sum(inteiras) / len(inteiras)).quantize(Decimal("0.01")), True
    else:
        precos = list(TipoIngresso.objects.filter(evento=evento, ativo=True, preco_inteira__gt=0)
                      .values_list("preco_inteira", flat=True))
        p.preco_medio = (sum(precos) / len(precos)).quantize(Decimal("0.01")) if precos else None
    pat = next((x for x in p.cotas if x.chave == "patrocinador"), None)
    if inc and pat:
        lista = list(inc.patrocinadores.all())
        total = sum((x.valor_investido or ZERO) for x in lista)
        for x in lista:
            parte = (x.valor_investido or ZERO) / total if total else (Decimal(1) / len(lista))
            p.patrocinadores.append({"nome": x.nome, "parte": round(parte * 100, 1), "ate": math.floor(pat.meta * parte)})
    if sessao is None and len(sessoes) > 1:
        p.por_sessao = [plano(evento, s) for s in sessoes]
    return p


def avisos(p, agora):
    """Avisos do plano, sem bloquear a venda (HU-192)."""
    from ingressos.models import TipoIngresso
    from pedidos.carrinho import preco as preco_de

    lista = []
    if p.preco_medio is not None and p.preco_medio_max is not None and p.preco_medio > p.preco_medio_max:
        lista.append(f"Preço médio do inteiro de {brl(p.preco_medio)} acima do teto de {brl(p.preco_medio_max)}.")
    tipos = list(TipoIngresso.objects.filter(evento=p.evento, ativo=True).prefetch_related("tipos_entrada"))
    for x in p.cotas:
        if x.tipo == CotaIncentivo.Tipo.PRECO_MAXIMO and x.preco_maximo is not None:
            precos = [preco_de(t, e) for t in tipos for e in t.tipos_entrada.all()]
            if not any(v and v <= x.preco_maximo for v in precos if v is not None):
                lista.append(f"{x.nome}: nenhum ingresso com preço até {brl(x.preco_maximo)}. Crie um para cumprir a cota.")
        if x.limite == CotaIncentivo.Limite.MAXIMO and x.realizado > x.meta:
            lista.append(f"{x.nome}: {x.realizado} ingressos, acima do máximo de {x.meta}.")
        perto = any(s.inicio - agora <= PERTO_DO_FIM for s in p.sessoes if s.inicio > agora) or (
            p.sessoes and all(s.inicio <= agora for s in p.sessoes))
        if x.limite == CotaIncentivo.Limite.MINIMO and x.realizado < x.meta and perto:
            lista.append(f"{x.nome}: {x.realizado} de {x.meta} no mínimo, perto do fim das vendas.")
    if p.meia_min is not None and p.vendidos and p.meia_pct < p.meia_min:
        lista.append(f"Meia de estudante em {str(p.meia_pct).replace('.', ',')}% dos vendidos, abaixo do mínimo de "
                     f"{p.meia_min.normalize():f}%.".replace(".%", "%"))
    return lista


def sobras(p):
    """Sobra das cotas máximas que a regra deixa ir para outra cota."""
    nomes = {x.chave: x.nome for x in p.cotas}
    return [f"{x.nome}: {x.meta - x.realizado} não usados podem ir para {nomes.get(x.sobra_para, x.sobra_para)}."
            for x in p.cotas if x.sobra_para and x.limite == CotaIncentivo.Limite.MAXIMO and x.meta > x.realizado]


def csv_texto(p, fuso):
    saida = io.StringIO()
    w = planilha.escritor(saida)
    w.writerow(["Sessão", "Ingressos do plano", "Cota", "Regra", "Meta", "Realizado", "Situação"])
    for parte in (p.por_sessao or [p]) + ([p] if p.por_sessao else []):
        rotulo = "Total" if parte is p and p.por_sessao else (
            datas.exibir(parte.sessoes[0].inicio, fuso) if len(parte.sessoes) == 1 else "Total")
        for x in parte.cotas:
            w.writerow([rotulo, parte.capacidade, x.nome, x.regra_txt, x.meta, x.realizado, "Ok" if x.ok else "Fora da regra"])
    w.writerow([])
    w.writerow(["Preço médio do inteiro", f"{p.preco_medio:.2f}".replace(".", ",") if p.preco_medio is not None else ""])
    w.writerow(["Meia de estudante (% dos vendidos)", str(p.meia_pct).replace(".", ",")])
    return "\ufeff" + saida.getvalue()


def pdf(p, fuso, gerado_em):
    from fpdf import FPDF

    from pedidos.emissao import _latin1 as t

    inc = incentivo_de(p.evento)
    doc = FPDF(format="A4", unit="mm")
    doc.set_title(t(f"Plano de distribuição - {p.evento.nome}"))
    doc.set_author("Gestão de Shows")
    doc.set_auto_page_break(True, margin=15)
    doc.add_page()
    doc.set_font("Helvetica", "B", 15)
    doc.multi_cell(0, 8, t(f"Plano de distribuição - {p.evento.nome}"), new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Helvetica", "", 9)
    doc.multi_cell(0, 5, t(f"{inc.regra_copia['nome']} · projeto {inc.numero_projeto or 'a informar'} · "
                           f"gerado em {datas.exibir(gerado_em, fuso)}"), new_x="LMARGIN", new_y="NEXT")
    doc.ln(3)
    for parte in (p.por_sessao or []) + [p]:
        titulo = "Total" if parte is p else datas.exibir(parte.sessoes[0].inicio, fuso)
        doc.set_font("Helvetica", "B", 10)
        doc.cell(0, 6, t(f"{titulo} · {parte.capacidade} ingressos no plano"), new_x="LMARGIN", new_y="NEXT")
        larg = (55, 60, 20, 22, 25)
        doc.set_font("Helvetica", "B", 8)
        for w, c in zip(larg, ("Cota", "Regra", "Meta", "Realizado", "Situação"), strict=True):
            doc.cell(w, 6, t(c), border=1)
        doc.ln()
        doc.set_font("Helvetica", "", 8)
        for x in parte.cotas:
            for w, v in zip(larg, (x.nome, x.regra_txt, str(x.meta), str(x.realizado), "Ok" if x.ok else "Fora da regra"),
                            strict=True):
                doc.cell(w, 6, t(v)[:40], border=1)
            doc.ln()
        doc.ln(3)
    doc.set_font("Helvetica", "", 9)
    doc.cell(0, 5, t(f"Preço médio do inteiro: {brl(p.preco_medio) if p.preco_medio is not None else '-'}"),
             new_x="LMARGIN", new_y="NEXT")
    doc.cell(0, 5, t(f"Meia de estudante: {p.meia_pct}% dos vendidos"), new_x="LMARGIN", new_y="NEXT")
    for a in avisos(p, gerado_em):
        doc.multi_cell(0, 5, t(f"Atenção: {a}"), new_x="LMARGIN", new_y="NEXT")
    doc.ln(2)
    doc.set_font("Helvetica", "", 7)
    doc.multi_cell(0, 4, t(AVISO_NORMA + " O sistema não envia nada ao órgão da lei."), new_x="LMARGIN", new_y="NEXT")
    return bytes(doc.output())
