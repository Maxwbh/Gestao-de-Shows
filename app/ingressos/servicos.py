"""Ingressos do evento no assistente, etapa 3 (HU-030, 032, 144, 171).

Cada ingresso tem um preço só (não há lote). A meia é configurada no próprio
ingresso: tipos de meia aceitos, regra de preço e máximo por sessão (vazio =
sem limite). O ingresso vale igual para todas as sessões do evento.
"""
import re
import secrets
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from zoneinfo import ZoneInfo

from django.db import transaction
from django.db.models import Max

from cadastros.models import TipoEntrada
from comum import datas
from eventos.models import EventoLocal, Sessao

from .models import EstoqueSessao, TipoIngresso, TipoIngressoEntrada

LIMITE_POR_PEDIDO_PADRAO = 6


def _limite_padrao():
    """Herdado de Configurações › Regras de venda (HU-112)."""
    from configuracoes.regras import limite_padrao

    return limite_padrao()
COTA_MEIA_LEI = Decimal("0.40")  # Lei 12.933/2013: só alerta, nunca é padrão


def inteira():
    """Criada na instalação (migração cadastros 0004); recriada se alguém a apagou."""
    return TipoEntrada.objects.get_or_create(
        nome_normalizado="inteira", defaults={"nome": "Inteira", "regra_preco": "percentual", "percentual_inteira": 100,
                                         "categoria": "inteira"}
    )[0]


def tipos_de_meia():
    return TipoEntrada.objects.filter(ativo=True, eh_meia_entrada=True).order_by("nome")


def capacidade_maxima(evento):
    """Maior capacidade do evento entre os seus locais; None sem sessões."""
    return EventoLocal.objects.filter(evento=evento).aggregate(m=Max("capacidade"))["m"]


def normalizar_codigo_acesso(texto):
    return re.sub(r"\s+", "", (texto or "")).upper()[:40]


def gerar_codigo_acesso():
    """Código do ingresso oculto (HU-034): 8 caracteres sem 0/O e 1/I, fáceis de ditar."""
    return "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(8))


DINHEIRO_MAXIMO = Decimal("10000000000")  # numeric(12,2): até 9.999.999.999,99


def ler_dinheiro(texto):
    """'80', '80,00', '1.234,56' ou '80.5' → Decimal com 2 casas; None se inválido."""
    texto = (texto or "").strip().replace("R$", "").strip()
    if not texto:
        return None
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        valor = Decimal(texto)
        if not valor.is_finite() or abs(valor) >= DINHEIRO_MAXIMO:
            return None
        return valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except InvalidOperation:
        return None


def dinheiro(valor):
    """Decimal → '1.234,56' (formato brasileiro, sem R$)."""
    if valor is None:
        return ""
    inteiro, _, centavos = f"{valor:.2f}".partition(".")
    grupos = []
    while len(inteiro) > 3:
        inteiro, grupos = inteiro[:-3], [inteiro[-3:], *grupos]
    return ".".join([inteiro, *grupos]) + "," + centavos


def preco_da_meia(preco_inteira, regra, percentual, valor):
    if regra == TipoIngresso.RegraMeia.VALOR_FIXO:
        return valor
    if preco_inteira is None or percentual is None:
        return None
    return (preco_inteira * percentual / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


# --- Modelos prontos (HU-144): preenchem o formulário; o produtor revisa e salva ---

MODELOS = {
    "gratuito": "Gratuito",
    "inteira_meia": "Inteira + Meia",
    "so_inteira": "Só inteira",
}
# O que cada modelo carrega, mostrado antes da escolha (HU-144).
DESCRICAO_MODELOS = {
    "gratuito": "R$ 0,00 · sem meia-entrada",
    "inteira_meia": "Meia ligada: 50% da inteira, todos os tipos de meia, sem limite de meias",
    "so_inteira": "Um preço só · sem meia-entrada",
}


def formulario_vazio(evento):
    cap = capacidade_maxima(evento)
    return {
        "nome": "Ingresso do espetáculo",
        "descricao": "",
        "preco_inteira": "",
        "tem_meia": False,
        # Se o produtor ligar a meia, todos os tipos já vêm marcados (ajuste em Mais opções).
        "tipos_meia": [str(t.pk) for t in tipos_de_meia()],
        "meia_regra": TipoIngresso.RegraMeia.PERCENTUAL,
        "meia_percentual": "50",
        "meia_valor": "",
        "max_meias_por_sessao": "",
        "quantidade_por_sessao": str(cap) if cap else "",
        "limite_por_pedido": str(_limite_padrao()),
        "periodo": "janela",
        "venda_inicio": "",
        "venda_fim": "",
        "visivel": True,
        "codigo_acesso": "",
    }


def formulario_do_modelo(evento, chave):
    dados = formulario_vazio(evento)
    if chave == "gratuito":
        dados.update(nome="Ingresso gratuito", preco_inteira="0,00")
    elif chave == "inteira_meia":
        # Num ingresso pago a meia vem ligada: 50% da inteira, sem limite (HU-144, HU-032).
        dados.update(tem_meia=True, tipos_meia=[str(t.pk) for t in tipos_de_meia()])
    return dados


def formulario_do_ingresso(tipo):
    fuso = ZoneInfo(tipo.evento.fuso_horario)
    meias = [str(pk) for pk in tipo.tipos_entrada.filter(eh_meia_entrada=True).values_list("pk", flat=True)]
    return {
        "nome": tipo.nome,
        "descricao": tipo.descricao,
        "preco_inteira": dinheiro(tipo.preco_inteira),
        "tem_meia": tipo.tem_meia,
        "tipos_meia": meias,
        "meia_regra": tipo.meia_regra,
        "meia_percentual": f"{tipo.meia_percentual.normalize():f}",
        "meia_valor": dinheiro(tipo.meia_valor),
        "max_meias_por_sessao": str(tipo.max_meias_por_sessao or ""),
        "quantidade_por_sessao": str(tipo.quantidade_por_sessao or ""),
        "limite_por_pedido": str(tipo.limite_por_pedido),
        "periodo": "datas" if tipo.venda_inicio or tipo.venda_fim else "janela",
        "venda_inicio": datas.exibir(tipo.venda_inicio, fuso),
        "venda_fim": datas.exibir(tipo.venda_fim, fuso),
        "visivel": tipo.visivel,
        "codigo_acesso": tipo.codigo_acesso,
    }


# --- Validação ---


@dataclass
class Leitura:
    dados: dict = field(default_factory=dict)  # valores limpos para gravar
    erros: dict = field(default_factory=dict)
    avisos: list = field(default_factory=list)

    @property
    def ok(self):
        return not self.erros


def _inteiro(texto, minimo=1):
    try:
        n = int(str(texto).strip())
    except (TypeError, ValueError):
        return None
    return n if n >= minimo else None


def _data_hora(texto, fuso):
    return datas.ler_data_hora(texto, fuso)


def validar(evento, form, tipo=None):
    """Confere o formulário (strings, como vêm da tela). Erros por campo."""
    r = Leitura()
    e, d = r.erros, r.dados
    d["nome"] = form.get("nome", "").strip()
    if not d["nome"]:
        e["nome"] = "Informe o nome do ingresso"
    d["descricao"] = form.get("descricao", "").strip()[:300]

    d["preco_inteira"] = ler_dinheiro(form.get("preco_inteira"))
    if d["preco_inteira"] is None or d["preco_inteira"] < 0:
        e["preco_inteira"] = "Informe o preço da inteira, ex.: 80,00 (0,00 = gratuito)"

    d["tem_meia"] = bool(form.get("tem_meia"))
    d["meia_regra"] = form.get("meia_regra") or TipoIngresso.RegraMeia.PERCENTUAL
    d["meia_percentual"], d["meia_valor"], d["max_meias_por_sessao"], d["tipos_meia"] = Decimal(50), None, None, []
    if d["tem_meia"]:
        if d["preco_inteira"] == 0:
            e["tem_meia"] = "Ingresso gratuito não tem meia-entrada"
        validos = {str(t.pk): t for t in tipos_de_meia()}
        d["tipos_meia"] = [validos[pk] for pk in form.get("tipos_meia", []) if pk in validos]
        if not d["tipos_meia"]:
            e["tipos_meia"] = "Escolha ao menos um tipo de meia aceito"
        if d["meia_regra"] == TipoIngresso.RegraMeia.VALOR_FIXO:
            d["meia_valor"] = ler_dinheiro(form.get("meia_valor"))
            inteira_ = d["preco_inteira"]
            if d["meia_valor"] is None or d["meia_valor"] < 0 or (inteira_ is not None and d["meia_valor"] > inteira_):
                e["meia_valor"] = "Informe o preço da meia, de 0,00 até o preço da inteira"
        else:
            d["meia_regra"] = TipoIngresso.RegraMeia.PERCENTUAL
            p = ler_dinheiro(form.get("meia_percentual"))
            if p is None or not (0 < p <= 100):
                e["meia_percentual"] = "Informe um percentual entre 1 e 100"
            else:
                d["meia_percentual"] = p
        if (form.get("max_meias_por_sessao") or "").strip():
            d["max_meias_por_sessao"] = _inteiro(form.get("max_meias_por_sessao"))
            if d["max_meias_por_sessao"] is None:
                e["max_meias_por_sessao"] = "Informe um número inteiro positivo ou deixe vazio (sem limite)"

    cap = capacidade_maxima(evento)
    d["quantidade_por_sessao"] = _inteiro(form.get("quantidade_por_sessao"))
    if d["quantidade_por_sessao"] is None:
        e["quantidade_por_sessao"] = "Informe a quantidade por sessão (número inteiro positivo)"
    elif cap is not None and d["quantidade_por_sessao"] > cap:
        e["quantidade_por_sessao"] = f"Quantidade {d['quantidade_por_sessao']} acima da capacidade da sessão (máx. {cap})"

    d["limite_por_pedido"] = _inteiro(form.get("limite_por_pedido") or _limite_padrao())
    if d["limite_por_pedido"] is None:
        e["limite_por_pedido"] = "Informe o limite por pedido (ao menos 1)"

    d["venda_inicio"] = d["venda_fim"] = None
    if form.get("periodo") == "datas":
        d["venda_inicio"] = _data_hora(form.get("venda_inicio"), evento.fuso_horario)
        d["venda_fim"] = _data_hora(form.get("venda_fim"), evento.fuso_horario)
        if d["venda_inicio"] is None:
            e["venda_inicio"] = "Informe a data e a hora de início das vendas"
        if d["venda_fim"] is None:
            e["venda_fim"] = "Informe a data e a hora de fim das vendas"
        elif d["venda_inicio"] and d["venda_fim"] <= d["venda_inicio"]:
            e["venda_fim"] = "O fim das vendas precisa ser depois do início"
    d["visivel"] = form.get("visivel", "1") in ("1", True)
    # Ingresso oculto (HU-034): código próprio ou gerado; visível não guarda código.
    d["codigo_acesso"] = ""
    if not d["visivel"]:
        codigo = normalizar_codigo_acesso(form.get("codigo_acesso", ""))
        if not codigo:
            codigo = (tipo.codigo_acesso if tipo else "") or gerar_codigo_acesso()
        if not re.fullmatch(r"[A-Z0-9-]{4,40}", codigo):
            e["codigo_acesso"] = "Use de 4 a 40 letras, números ou hífen"
        elif TipoIngresso.objects.filter(evento=evento, codigo_acesso=codigo).exclude(pk=getattr(tipo, "pk", None)).exists():
            e["codigo_acesso"] = "Outro ingresso do evento já usa este código"
        d["codigo_acesso"] = codigo

    # Lei 12.933/2013: só alerta se o máximo de Meias ficar abaixo de 40% (HU-032, HU-171).
    maximo, qtd = d["max_meias_por_sessao"], d["quantidade_por_sessao"]
    if not e and maximo and qtd and any(t.conta_na_cota_meia for t in d["tipos_meia"]) and maximo < qtd * COTA_MEIA_LEI:
        r.avisos.append(
            f"Máximo de {maximo} Meias abaixo de 40% dos {qtd} ingressos por sessão (referência da Lei 12.933/2013). "
            "É só um alerta: o ingresso pode ser salvo assim."
        )
    return r


# --- Gravação ---


def salvar(evento, leitura, tipo=None):
    d = leitura.dados
    campos = {k: d[k] for k in (
        "nome", "descricao", "preco_inteira", "tem_meia", "meia_regra", "meia_percentual", "meia_valor",
        "max_meias_por_sessao", "quantidade_por_sessao", "limite_por_pedido", "venda_inicio", "venda_fim", "visivel",
        "codigo_acesso",
    )}
    with transaction.atomic():
        if tipo is None:
            ordem = (TipoIngresso.objects.filter(evento=evento).aggregate(m=Max("ordem"))["m"] or 0) + 1
            tipo = TipoIngresso.objects.create(evento=evento, ordem=ordem, **campos)
        else:
            for k, v in campos.items():
                setattr(tipo, k, v)
            tipo.save()
        aceitos = [inteira(), *(d["tipos_meia"] if d["tem_meia"] else [])]
        TipoIngressoEntrada.objects.filter(tipo_ingresso=tipo).exclude(tipo_entrada__in=aceitos).delete()
        for t in aceitos:
            TipoIngressoEntrada.objects.get_or_create(tipo_ingresso=tipo, tipo_entrada=t)
        _avancar(evento)
    return tipo


def _avancar(evento):
    if evento.etapa_assistente < 3:
        evento.etapa_assistente = 3
    evento.save()


def tem_vendas(tipo):
    return tipo.itens.exists() or EstoqueSessao.objects.filter(tipo_ingresso=tipo, ocupados__gt=0).exists()


def excluir(tipo):
    """Só enquanto não houver vendas (HU-030). Devolve a mensagem de erro ou None."""
    if tem_vendas(tipo):
        return "Este ingresso já tem vendas e não pode ser excluído. Oculte-o para parar de vender."
    tipo.delete()
    return None


def duplicar(original):
    with transaction.atomic():
        tipo = TipoIngresso.objects.get(pk=original.pk)
        aceitos = list(tipo.tipos_entrada.all())
        ordem = (TipoIngresso.objects.filter(evento=tipo.evento).aggregate(m=Max("ordem"))["m"] or 0) + 1
        tipo.pk = None
        tipo._state.adding = True
        tipo.nome = f"{tipo.nome} (cópia)"[:120]
        if not tipo.visivel:  # cada ingresso oculto tem o próprio link (HU-024)
            tipo.codigo_acesso = gerar_codigo_acesso()
        tipo.ordem = ordem
        tipo.save()
        TipoIngressoEntrada.objects.bulk_create([TipoIngressoEntrada(tipo_ingresso=tipo, tipo_entrada=t) for t in aceitos])
    return tipo


def mover(tipo, passo):
    """Sobe (-1) ou desce (+1) o ingresso na lista (HU-144)."""
    lista = list(TipoIngresso.objects.filter(evento=tipo.evento).order_by("ordem", "pk"))
    i = next(n for n, t in enumerate(lista) if t.pk == tipo.pk)
    j = i + passo
    if 0 <= j < len(lista):
        lista[i], lista[j] = lista[j], lista[i]
        for n, t in enumerate(lista, start=1):
            if t.ordem != n:
                TipoIngresso.objects.filter(pk=t.pk).update(ordem=n)


def resumo_por_sessao(evento):
    """Capacidade, ingressos à venda e máximo de Meias de cada sessão (T04).

    Inteira e Meia dividem os mesmos lugares; a venda para no primeiro limite.
    """
    tipos = list(TipoIngresso.objects.filter(evento=evento, ativo=True))
    linhas = []
    for s in Sessao.objects.filter(evento_local__evento=evento).select_related("evento_local__local").order_by("inicio"):
        cap = s.evento_local.capacidade
        a_venda = min(cap, sum(min(t.quantidade_por_sessao or cap, cap) for t in tipos))
        com_meia = [t for t in tipos if t.tem_meia]
        if not com_meia:
            meias = "—"
        elif any(t.max_meias_por_sessao is None for t in com_meia):
            meias = "Sem limite"
        else:
            meias = str(min(a_venda, sum(t.max_meias_por_sessao for t in com_meia)))
        linhas.append({"sessao": s, "local": s.evento_local.local, "capacidade": cap, "a_venda": a_venda, "meias": meias})
    return linhas
