"""Cupons no painel: lista, criar, editar, pausar e duplicar (HU-130, 131, 132, 134, 135).

O cupom rápido do assistente (``rapido``) continua para o caso comum. Aqui ficam
todos os tipos de desconto, as regras de uso e as faixas. Cupons de kit são
geridos na aba Kits (um por comprador) e não entram nesta lista; as cortesias
aparecem para consulta e são emitidas na aba Cortesias do evento.
"""
from dataclasses import dataclass, field

from django.db import IntegrityError, transaction
from django.utils import timezone

from comum import datas
from comum.models import TipoDesconto
from eventos import publicacao
from ingressos import servicos as ing
from ingressos.models import TipoIngresso

from . import rapido
from .models import Cupom, FaixaCupom
from .rapido import brl
from .servicos import texto_quantidade

TIPOS = [
    (TipoDesconto.PERCENTUAL, "Percentual"),
    (TipoDesconto.VALOR_POR_INGRESSO, "R$ por ingresso"),
    (TipoDesconto.VALOR_POR_PEDIDO, "R$ por pedido"),
    (TipoDesconto.GRATUITO, "Ingresso gratuito"),
]
TIPOS_FAIXA = [(TipoDesconto.PERCENTUAL, "%"), (TipoDesconto.VALOR_POR_INGRESSO, "R$ por ingresso"),
               (TipoDesconto.GRATUITO, "Gratuito")]
MAX_FAIXAS = 3
FUSO = "America/Sao_Paulo"

SITUACOES = [
    ("", "Todos"), ("ativo", "Ativo"), ("agendado", "Agendado"), ("pausado", "Pausado"), ("esgotado", "Esgotado"),
    ("expirado", "Expirado"), ("usado", "Usado"), ("cancelado", "Cancelado"),
]
ROTULOS = dict(SITUACOES)
ORIGENS = [("", "Todos"), (Cupom.Origem.PROMOCIONAL, "Promocional"), (Cupom.Origem.CORTESIA, "Cortesia")]


# --- Textos ---

def _num(v):
    return f"{v:.0f}" if v == v.to_integral() else f"{v}".replace(".", ",")


def texto_desconto(tipo, valor):
    if tipo == TipoDesconto.PERCENTUAL:
        return f"{_num(valor)}%"
    if tipo == TipoDesconto.VALOR_POR_INGRESSO:
        return f"{brl(valor)} por ingresso"
    if tipo == TipoDesconto.VALOR_POR_PEDIDO:
        return f"{brl(valor)} por pedido"
    if tipo == TipoDesconto.GRATUITO:
        return "100%"
    return "Desconto a definir"


def texto_com_faixas(tipo, valor, faixas):
    """Ex.: "100% nos 2 primeiros usos · depois 20%"."""
    if not faixas:
        return texto_desconto(tipo, valor)
    partes, acumulado = [], 0
    for f in faixas:
        de = acumulado + 1
        acumulado += f["quantidade"]
        usos = "no 1º uso" if acumulado == 1 else (f"nos {acumulado} primeiros usos" if de == 1 else f"do {de}º ao {acumulado}º uso")
        partes.append(f"{texto_desconto(f['tipo_desconto'], f['valor_desconto'])} {usos}")
    return " · ".join(partes) + f" · depois {texto_desconto(tipo, valor)}"


def _faixas_de(cupom):
    return [{"quantidade": f.quantidade, "tipo_desconto": f.tipo_desconto, "valor_desconto": f.valor_desconto}
            for f in cupom.faixas.order_by("ordem")]


def descricao(cupom):
    """Coluna Desconto da lista."""
    faixas = _faixas_de(cupom)
    texto = texto_com_faixas(cupom.tipo_desconto, cupom.valor_desconto, faixas)
    if cupom.tipo_desconto == TipoDesconto.GRATUITO and not faixas:
        texto = "Ingresso gratuito"
    if cupom.vale_para != Cupom.ValePara.INTEIRA_E_MEIA:
        texto += f" · {Cupom.ValePara(cupom.vale_para).label}"
    return texto


def resumo(d, eventos, tipos=()):
    """Resumo em linguagem natural antes de salvar (HU-131, protótipo C03).

    Ex.: "10% de desconto em todos os ingressos do Festival Expressar 2026, de 02/12/2026 00:00 a
    20/12/2026 23:59, até 50 usos (1 por CPF)."
    """
    if d.get("tipo_desconto") != TipoDesconto.GRATUITO and not d.get("valor_desconto"):
        return ""
    desconto = texto_com_faixas(d["tipo_desconto"], d.get("valor_desconto"), d.get("faixas") or [])
    if d["tipo_desconto"] == TipoDesconto.GRATUITO and not d.get("faixas"):
        desconto = "Ingresso gratuito"
    elif d["tipo_desconto"] == TipoDesconto.VALOR_POR_PEDIDO:
        desconto = f"{brl(d['valor_desconto'])} de desconto por pedido"
    else:
        desconto += " de desconto"
    alvo = {"inteira_e_meia": "", "so_inteira": " na Inteira", "so_meia": " na Meia"}[d["vale_para"]]
    nomes = [e.nome for e in eventos]
    onde = (" e ".join([", ".join(nomes[:-1]), nomes[-1]]) if len(nomes) > 1 else nomes[0]) if nomes else "(escolha o evento)"
    ingressos = f"em {', '.join(t.nome for t in tipos)}" if tipos else "em todos os ingressos"
    texto = f"{desconto}{alvo} {ingressos} {'dos eventos' if len(nomes) > 1 else 'do'} {onde}"
    de, ate = d.get("valido_de"), d.get("valido_ate")
    if de and ate:
        texto += f", de {datas.exibir(de, FUSO)} a {datas.exibir(ate, FUSO)}"
    elif ate:
        texto += f", até {datas.exibir(ate, FUSO)}"
    elif de:
        texto += f", a partir de {datas.exibir(de, FUSO)}, até o fim das vendas"
    else:
        texto += ", até o fim das vendas"
    if d.get("limite_usos"):
        texto += f", até {d['limite_usos']} uso{'s' if d['limite_usos'] > 1 else ''}"
    else:
        texto += ", sem limite de usos"
    if d.get("usos_por_cpf"):
        texto += f" ({d['usos_por_cpf']} por CPF)"
    if d.get("min_ingressos_pedido") or d.get("max_ingressos_pedido"):
        texto += ", em pedidos " + texto_quantidade(d.get("min_ingressos_pedido"), d.get("max_ingressos_pedido"))
    return texto + "."


# --- Situação e lista ---

def situacao(cupom, agora=None):
    """Situação mostrada: "esgotado" e "expirado" são calculados (usos podem voltar)."""
    agora = agora or timezone.now()
    if cupom.situacao in (Cupom.Situacao.CANCELADO, Cupom.Situacao.FINALIZADO):
        return "cancelado"
    if (cupom.origem == Cupom.Origem.CORTESIA or cupom.lote_id) and cupom.usos_feitos:
        return "usado"
    if cupom.situacao == Cupom.Situacao.PAUSADO:
        return "pausado"
    if cupom.situacao == Cupom.Situacao.EXPIRADO or (cupom.valido_ate and cupom.valido_ate <= agora):
        return "expirado"
    if cupom.limite_usos is not None and cupom.usos_feitos >= cupom.limite_usos:
        return "esgotado"
    if cupom.valido_de and cupom.valido_de > agora:
        return "agendado"
    return "ativo"


def listar(eventos_permitidos, q="", evento="", status="", origem="", agora=None):
    agora = agora or timezone.now()
    qs = Cupom.objects.filter(origem__in=[Cupom.Origem.PROMOCIONAL, Cupom.Origem.CORTESIA],
                              eventos__in=eventos_permitidos).distinct()
    if q:
        qs = qs.filter(codigo_normalizado__contains=q.strip().upper())
    else:
        qs = qs.filter(lote__isnull=True)  # códigos de lote aparecem na seção Lotes e na busca (HU-133)
    if evento:
        qs = qs.filter(eventos__pk=evento)
    if origem:
        qs = qs.filter(origem=origem)
    linhas = []
    for c in qs.select_related("lote").prefetch_related("eventos", "faixas").order_by("origem", "-criado_em"):
        s = situacao(c, agora)
        if status and s != status:
            continue
        faixas = list(c.faixas.all())
        usados_faixa = ""
        if faixas and c.usos_feitos < sum(f.quantidade for f in faixas):
            primeira = faixas[0]
            usados_faixa = f"Faixa de {texto_desconto(primeira.tipo_desconto, primeira.valor_desconto)}: " \
                           f"{min(c.usos_feitos, primeira.quantidade)} de {primeira.quantidade} usos feitos"
        linhas.append({"cupom": c, "situacao": s, "rotulo": ROTULOS[s], "descricao": descricao(c),
                       "eventos": [e.nome for e in c.eventos.all()], "faixa": usados_faixa})
    return linhas


def resumo_cortesias(linhas):
    cortesias = [x for x in linhas if x["cupom"].origem == Cupom.Origem.CORTESIA]
    if not cortesias:
        return ""
    usadas = sum(1 for x in cortesias if x["situacao"] == "usado")
    canceladas = sum(1 for x in cortesias if x["situacao"] == "cancelado")
    return f"{len(cortesias)} emitida{'s' if len(cortesias) > 1 else ''} · {usadas} usada{'s' if usadas != 1 else ''} · " \
           f"{len(cortesias) - usadas - canceladas} a usar · {canceladas} cancelada{'s' if canceladas != 1 else ''}"


# --- Formulário ---

def _valor_txt(tipo, valor):
    if valor is None:
        return ""
    return _num(valor) if tipo == TipoDesconto.PERCENTUAL else ing.dinheiro(valor)


def formulario(cupom=None, evento=None):
    if cupom is None:
        return {"eventos": [str(evento.pk)] if evento else [], "codigo": gerar_codigo(evento, 10),
                "tipo_desconto": TipoDesconto.PERCENTUAL, "valor": "10", "vale_para": Cupom.ValePara.INTEIRA_E_MEIA,
                "valido_de": "", "valido_ate": "", "limite_usos": "", "usos_por_cpf": "", "min_ingressos_pedido": "",
                "max_ingressos_pedido": "", "tipos_ingresso": [], "faixas": [_faixa_vazia() for _ in range(MAX_FAIXAS)],
                "ativo": True}
    faixas = [{"quantidade": str(f.quantidade), "tipo_desconto": f.tipo_desconto,
               "valor": _valor_txt(f.tipo_desconto, f.valor_desconto)} for f in cupom.faixas.order_by("ordem")]
    faixas += [_faixa_vazia() for _ in range(MAX_FAIXAS - len(faixas))]
    return {
        "eventos": [str(e.pk) for e in cupom.eventos.all()], "codigo": cupom.codigo, "tipo_desconto": cupom.tipo_desconto,
        "valor": _valor_txt(cupom.tipo_desconto, cupom.valor_desconto), "vale_para": cupom.vale_para,
        "valido_de": datas.exibir(cupom.valido_de, FUSO) if cupom.valido_de else "",
        "valido_ate": datas.exibir(cupom.valido_ate, FUSO) if cupom.valido_ate else "",
        "limite_usos": str(cupom.limite_usos or ""), "usos_por_cpf": str(cupom.usos_por_cpf or ""),
        "min_ingressos_pedido": str(cupom.min_ingressos_pedido or ""),
        "max_ingressos_pedido": str(cupom.max_ingressos_pedido or ""),
        "tipos_ingresso": [str(t.pk) for t in cupom.tipos_ingresso.all()], "faixas": faixas,
        "ativo": cupom.situacao != Cupom.Situacao.PAUSADO,
    }


def _faixa_vazia():
    return {"quantidade": "", "tipo_desconto": TipoDesconto.PERCENTUAL, "valor": ""}


def ler_post(post):
    f = {c: (post.get(c) or "").strip() for c in (
        "codigo", "tipo_desconto", "valor", "vale_para", "valido_de", "valido_ate", "limite_usos", "usos_por_cpf",
        "min_ingressos_pedido", "max_ingressos_pedido")}
    f["eventos"] = post.getlist("eventos")
    f["tipos_ingresso"] = post.getlist("tipos_ingresso")
    f["faixas"] = [{"quantidade": (post.get(f"faixa_quantidade_{i}") or "").strip(),
                    "tipo_desconto": post.get(f"faixa_tipo_{i}") or TipoDesconto.PERCENTUAL,
                    "valor": (post.get(f"faixa_valor_{i}") or "").strip()} for i in range(MAX_FAIXAS)]
    f["confirmar"] = bool(post.get("confirmar_desconto"))
    f["ativo"] = ler_ativo(post)
    return f


def ler_ativo(post):
    """Switch Ativo: True/False quando o formulário o trouxe; None (não mexe na situação) quando não trouxe."""
    return post.get("ativo") == "1" if post.get("ativo_no_form") else None


@dataclass
class Leitura:
    erros: dict = field(default_factory=dict)
    dados: dict = field(default_factory=dict)
    eventos: list = field(default_factory=list)
    tipos: list = field(default_factory=list)
    pede_confirmacao: bool = False

    @property
    def ok(self):
        return not self.erros


def _inteiro(texto, campo, erros, rotulo):
    if not texto:
        return None
    if texto.isdecimal() and int(texto) > 0:
        return int(texto)
    erros[campo] = f"{rotulo}: informe um número inteiro positivo ou deixe vazio"
    return None


def _desconto(tipo, texto, erros, campo):
    if tipo == TipoDesconto.GRATUITO:
        return None
    valor = ing.ler_dinheiro(texto)
    if valor is None or valor <= 0:
        erros[campo] = "Informe o desconto (maior que zero)"
    elif tipo == TipoDesconto.PERCENTUAL and valor > 100:
        erros[campo] = "O percentual vai até 100%"
    return valor


def validar(form, eventos_permitidos, cupom=None):
    erros, d = {}, {}
    ids = [int(x) for x in form["eventos"] if x.isdecimal()]
    eventos = list(eventos_permitidos.filter(pk__in=ids).order_by("nome"))
    if not eventos:
        erros["eventos"] = "Escolha ao menos um evento"
    codigo = form["codigo"].upper()
    if not codigo:
        erros["codigo"] = "Informe o código ou clique em Gerar código"
    elif len(codigo) > 40 or not all(c.isalnum() or c in "-_" for c in codigo):
        erros["codigo"] = "Use até 40 letras, números, - ou _"
    elif Cupom.objects.filter(codigo_normalizado=codigo).exclude(pk=getattr(cupom, "pk", None)).exists():
        erros["codigo"] = f"O código {codigo} já existe. Corrija ou gere outro."
    d["codigo"] = codigo
    tipo = form["tipo_desconto"] if form["tipo_desconto"] in dict(TIPOS) else TipoDesconto.PERCENTUAL
    d["tipo_desconto"] = tipo
    d["valor_desconto"] = _desconto(tipo, form["valor"], erros, "valor")
    d["vale_para"] = form["vale_para"] if form["vale_para"] in Cupom.ValePara.values else Cupom.ValePara.INTEIRA_E_MEIA
    for campo, rotulo in (("valido_de", "Válido de"), ("valido_ate", "Até")):
        d[campo] = None
        if form[campo]:
            d[campo] = datas.ler_data_hora(form[campo], FUSO)
            if d[campo] is None:
                erros[campo] = f"{rotulo}: data inválida, use dd/mm/aaaa hh:mm"
    if d["valido_de"] and d["valido_ate"] and d["valido_ate"] <= d["valido_de"]:
        erros["valido_ate"] = "O fim da validade precisa ser depois do início"
    d["limite_usos"] = _inteiro(form["limite_usos"], "limite_usos", erros, "Limite total")
    if cupom and d["limite_usos"] and d["limite_usos"] < cupom.usos_feitos:
        erros["limite_usos"] = f"O cupom já tem {cupom.usos_feitos} usos"
    d["usos_por_cpf"] = _inteiro(form["usos_por_cpf"], "usos_por_cpf", erros, "Usos por CPF")
    d["min_ingressos_pedido"] = _inteiro(form["min_ingressos_pedido"], "min_ingressos_pedido", erros, "Mínimo")
    d["max_ingressos_pedido"] = _inteiro(form["max_ingressos_pedido"], "max_ingressos_pedido", erros, "Máximo")
    if d["min_ingressos_pedido"] and d["max_ingressos_pedido"] and d["max_ingressos_pedido"] < d["min_ingressos_pedido"]:
        erros["max_ingressos_pedido"] = "O máximo precisa ser maior ou igual ao mínimo"
    # Restrição a tipos de ingresso: só os dos eventos escolhidos.
    tipos_ids = [int(x) for x in form["tipos_ingresso"] if x.isdecimal()]
    tipos = list(TipoIngresso.objects.filter(pk__in=tipos_ids, evento__in=eventos).order_by("evento__nome", "ordem"))
    # Faixas: as linhas com quantidade preenchida, na ordem.
    faixas = []
    usado = cupom is not None and cupom.usos_feitos > 0
    if usado:
        faixas = _faixas_de(cupom)  # depois do 1º uso as faixas não mudam
    else:
        for i, fx in enumerate(form["faixas"]):
            if not fx["quantidade"] and not fx["valor"]:
                continue
            qtd = _inteiro(fx["quantidade"], f"faixa_{i}", erros, f"Faixa {i + 1}, usos")
            if fx["quantidade"] == "":
                erros[f"faixa_{i}"] = f"Faixa {i + 1}: informe quantos usos têm este desconto"
            ftipo = fx["tipo_desconto"] if fx["tipo_desconto"] in dict(TIPOS_FAIXA) else TipoDesconto.PERCENTUAL
            fvalor = _desconto(ftipo, fx["valor"], erros, f"faixa_{i}")
            if qtd:
                faixas.append({"quantidade": qtd, "tipo_desconto": ftipo, "valor_desconto": fvalor})
        if faixas and tipo == TipoDesconto.VALOR_POR_PEDIDO:
            erros["faixas"] = "Faixas valem por ingresso: use percentual, R$ por ingresso ou gratuito no cupom"
    d["faixas"] = faixas
    pede = False
    if usado and not erros and (cupom.tipo_desconto == TipoDesconto.VALOR_POR_PEDIDO) != (tipo == TipoDesconto.VALOR_POR_PEDIDO):
        # O uso é contado por pedido ou por ingresso conforme o tipo: trocar depois dos usos desconta errado na devolução.
        erros["valor"] = "Com usos feitos, o desconto por pedido não pode virar por ingresso (nem o contrário). Crie outro cupom."
    if usado and not erros:
        mudou = (cupom.tipo_desconto, cupom.valor_desconto, cupom.vale_para) != (tipo, d["valor_desconto"], d["vale_para"])
        if mudou and not form.get("confirmar"):
            pede = True
            erros["confirmar_desconto"] = (f"Este cupom já tem {cupom.usos_feitos} uso{'s' if cupom.usos_feitos > 1 else ''}. "
                                           "Confirme a mudança do desconto: os pedidos feitos não mudam.")
    return Leitura(erros, d, eventos, tipos, pede)


@transaction.atomic
def salvar(leitura, usuario, cupom=None):
    """Grava o cupom promocional. Devolve (cupom, erros); a corrida pelo mesmo código vira erro de campo."""
    novo = cupom is None
    antes = None if novo else {"desconto": descricao(cupom), "situacao": cupom.situacao}
    if novo:
        cupom = Cupom(origem=Cupom.Origem.PROMOCIONAL, criado_por=usuario)
    else:
        # Relido com trava: usos e situação mudam no checkout e em outra aba; só os campos do formulário são gravados.
        cupom = Cupom.objects.select_for_update().get(pk=cupom.pk)
    campos = [c for c in leitura.dados if c != "faixas"]
    for campo in campos:
        setattr(cupom, campo, leitura.dados[campo])
    try:
        with transaction.atomic():
            cupom.save() if novo else cupom.save(update_fields=[*campos, "codigo_normalizado", "atualizado_em"])
    except IntegrityError:
        return None, {"codigo": f"O código {cupom.codigo} já existe. Corrija ou gere outro."}
    cupom.eventos.set(leitura.eventos)
    cupom.tipos_ingresso.set(leitura.tipos)
    if not cupom.usos.exists():  # uso devolvido ainda aponta para a faixa
        cupom.faixas.all().delete()
        for ordem, f in enumerate(leitura.dados["faixas"], 1):
            FaixaCupom.objects.create(cupom=cupom, ordem=ordem, **f)
    for evento in leitura.eventos:
        publicacao.auditar(usuario, "cupom.criar" if novo else "cupom.editar", evento,
                           {"cupom": cupom.codigo, "desconto": descricao(cupom)}, antes)
    return cupom, {}


def pausar(cupom, pausar_, usuario):
    """Pausar impede novos usos na hora; pedidos pagos e usos reservados seguem (HU-135)."""
    novo = Cupom.Situacao.PAUSADO if pausar_ else Cupom.Situacao.ATIVO
    de = Cupom.Situacao.ATIVO if pausar_ else Cupom.Situacao.PAUSADO
    if Cupom.objects.filter(pk=cupom.pk, situacao=de).update(situacao=novo, atualizado_em=timezone.now()) != 1:
        return False
    for evento in cupom.eventos.all():
        publicacao.auditar(usuario, "cupom.pausar" if pausar_ else "cupom.retomar", evento, {"cupom": cupom.codigo})
    return True


@transaction.atomic
def duplicar(cupom, usuario):
    """Cópia com as mesmas regras, código novo e sem usos; nasce pausada para revisar antes de divulgar."""
    eventos = list(cupom.eventos.all())
    for _ in range(20):
        valor = cupom.valor_desconto if cupom.tipo_desconto == TipoDesconto.PERCENTUAL else ""
        codigo = gerar_codigo(eventos[0] if eventos else None, valor or "")
        if not Cupom.objects.filter(codigo_normalizado=codigo).exists():
            break
    copia = Cupom.objects.create(
        codigo=codigo, origem=Cupom.Origem.PROMOCIONAL, situacao=Cupom.Situacao.PAUSADO, tipo_desconto=cupom.tipo_desconto,
        valor_desconto=cupom.valor_desconto, vale_para=cupom.vale_para, limite_usos=cupom.limite_usos,
        usos_por_cpf=cupom.usos_por_cpf, min_ingressos_pedido=cupom.min_ingressos_pedido,
        max_ingressos_pedido=cupom.max_ingressos_pedido, valido_de=cupom.valido_de, valido_ate=cupom.valido_ate,
        criado_por=usuario,
    )
    copia.eventos.set(eventos)
    copia.tipos_ingresso.set(cupom.tipos_ingresso.all())
    for f in cupom.faixas.order_by("ordem"):
        FaixaCupom.objects.create(cupom=copia, ordem=f.ordem, quantidade=f.quantidade, tipo_desconto=f.tipo_desconto,
                                  valor_desconto=f.valor_desconto)
    for evento in eventos:
        publicacao.auditar(usuario, "cupom.duplicar", evento, {"cupom": copia.codigo, "de": cupom.codigo})
    return copia


def tipos_por_evento(eventos):
    """Ingressos de cada evento, para a restrição opcional."""
    return [(e, list(TipoIngresso.objects.filter(evento=e, ativo=True).order_by("ordem"))) for e in eventos]


def gerar_codigo(evento=None, desconto=""):
    """Código legível a partir do 1º evento escolhido (ex.: FESTIVAL10-K7P2); sem evento, CUPOM10-K7P2."""
    if evento is None:
        return rapido.gerar_codigo(type("E", (), {"nome": "cupom"})(), desconto)
    return rapido.gerar_codigo(evento, desconto)
