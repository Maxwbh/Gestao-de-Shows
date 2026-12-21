"""Cupom rápido aberto pelo assistente (HU-130).

Obrigatórios: código e desconto. Padrões: vale para todos os ingressos do
evento, sem limite de usos e até o fim das vendas. Validade e limite de usos
ficam em "Mais opções". O código é único sem diferenciar maiúsculas.
"""
import secrets
from dataclasses import dataclass, field

from django.db import IntegrityError, transaction
from django.utils.text import slugify

from comum import datas
from comum.models import TipoDesconto
from ingressos import servicos as ing

from .models import Cupom
from .servicos import calcular_desconto

TIPOS = {
    TipoDesconto.PERCENTUAL: "% de desconto",
    TipoDesconto.VALOR_POR_INGRESSO: "R$ por ingresso",
}
LETRAS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # sem 0/O e 1/I


def brl(valor):
    return f"R$ {ing.dinheiro(valor)}"


def gerar_codigo(evento, desconto=""):
    """Código legível, ex.: FESTIVAL10-K7P2."""
    base = slugify(evento.nome).split("-")[0].upper()[:10] or "SHOW"
    n = str(desconto).split(",")[0].split(".")[0].strip()
    sufixo = "".join(secrets.choice(LETRAS) for _ in range(4))
    return f"{base}{n if n.isdecimal() else ''}-{sufixo}"


def cupons_do_evento(evento):
    return Cupom.objects.filter(eventos=evento, origem=Cupom.Origem.PROMOCIONAL).exclude(
        situacao=Cupom.Situacao.CANCELADO
    ).order_by("criado_em")


def da_pagina(evento, agora):
    """Cupom de lançamento que a página pública mostra: só se estiver valendo agora (HU-130)."""
    for c in cupons_do_evento(evento).filter(na_pagina=True, lote__isnull=True, situacao=Cupom.Situacao.ATIVO):
        if (c.valido_de and c.valido_de > agora) or (c.valido_ate and c.valido_ate <= agora):
            continue
        if c.limite_usos is not None and c.usos_feitos >= c.limite_usos:
            continue
        return c
    return None


def formulario(evento, cupom=None):
    if cupom is None:
        return {"codigo": gerar_codigo(evento, 10), "tipo_desconto": TipoDesconto.PERCENTUAL, "valor": "10",
                "vale_para": Cupom.ValePara.INTEIRA_E_MEIA, "limite_usos": "", "valido_ate": ""}
    valor = cupom.valor_desconto
    return {
        "codigo": cupom.codigo,
        "tipo_desconto": cupom.tipo_desconto,
        "valor": f"{valor:.0f}" if cupom.tipo_desconto == TipoDesconto.PERCENTUAL and valor == valor.to_integral()
        else ing.dinheiro(valor),
        "vale_para": cupom.vale_para,
        "limite_usos": str(cupom.limite_usos or ""),
        "valido_ate": datas.exibir(cupom.valido_ate, evento.fuso_horario)
        if cupom.valido_ate else "",
    }


def aplicar(preco, tipo_desconto, valor):
    """Preço com o desconto de 1 uso; a mesma conta da compra (``servicos.calcular_desconto``)."""
    if preco is None or valor is None:
        return preco
    return preco - calcular_desconto(tipo_desconto, valor, preco)


def vale(vale_para, tipo):
    """``tipo``: "inteira" ou "meia"."""
    return vale_para == Cupom.ValePara.INTEIRA_E_MEIA or vale_para == f"so_{tipo}"


def efeito(evento, tipo_desconto, valor, vale_para):
    """Resumo antes de salvar, por ingresso: "Inteira R$ 80,00 → R$ 72,00 · Meia R$ 40,00 sem desconto"."""
    from ingressos.models import TipoIngresso

    linhas = []
    for t in TipoIngresso.objects.filter(evento=evento, ativo=True):
        partes = []
        precos = [("Inteira", "inteira", t.preco_inteira)]
        if t.tem_meia:
            precos.append(("Meia", "meia", ing.preco_da_meia(t.preco_inteira, t.meia_regra, t.meia_percentual, t.meia_valor)))
        for rotulo, chave, preco in precos:
            if vale(vale_para, chave) and valor:
                partes.append(f"{rotulo} {brl(preco)} → {brl(aplicar(preco, tipo_desconto, valor))}")
            else:
                partes.append(f"{rotulo} {brl(preco)} sem desconto")
        linhas.append({"ingresso": t.nome, "texto": " · ".join(partes)})
    return linhas


def descricao(cupom):
    v = cupom.valor_desconto
    if cupom.tipo_desconto == TipoDesconto.PERCENTUAL:
        txt = f"{v:.0f}%" if v == v.to_integral() else f"{v}%".replace(".", ",")
    else:
        txt = f"{brl(v)} por ingresso"
    return f"{txt} · {Cupom.ValePara(cupom.vale_para).label}"


@dataclass
class Leitura:
    erros: dict = field(default_factory=dict)
    dados: dict = field(default_factory=dict)

    @property
    def ok(self):
        return not self.erros


def validar(evento, form, cupom=None):
    erros, d = {}, {}
    codigo = (form.get("codigo") or "").strip().upper()
    if not codigo:
        erros["codigo"] = "Informe o código ou clique em Gerar código"
    elif len(codigo) > 40 or not all(c.isalnum() or c in "-_" for c in codigo):
        erros["codigo"] = "Use até 40 letras, números, - ou _"
    elif Cupom.objects.filter(codigo_normalizado=codigo).exclude(pk=getattr(cupom, "pk", None)).exists():
        erros["codigo"] = f"O código {codigo} já existe. Corrija ou gere outro."
    d["codigo"] = codigo
    tipo = form.get("tipo_desconto")
    if tipo not in TIPOS:
        tipo = TipoDesconto.PERCENTUAL
    d["tipo_desconto"] = tipo
    valor = ing.ler_dinheiro(form.get("valor"))
    if valor is None or valor <= 0:
        erros["valor"] = "Informe o desconto (maior que zero)"
    elif tipo == TipoDesconto.PERCENTUAL and valor > 100:
        erros["valor"] = "O percentual vai até 100%"
    d["valor_desconto"] = valor
    vale_para = form.get("vale_para")
    d["vale_para"] = vale_para if vale_para in Cupom.ValePara.values else Cupom.ValePara.INTEIRA_E_MEIA
    limite = (form.get("limite_usos") or "").strip()
    d["limite_usos"] = None
    if limite:
        if limite.isdecimal() and int(limite) > 0:
            d["limite_usos"] = int(limite)
            if cupom and int(limite) < cupom.usos_feitos:
                erros["limite_usos"] = f"O cupom já tem {cupom.usos_feitos} usos"
        else:
            erros["limite_usos"] = "Informe um número inteiro positivo ou deixe vazio (sem limite)"
    ate = (form.get("valido_ate") or "").strip()
    d["valido_ate"] = None
    if ate:
        d["valido_ate"] = datas.ler_data_hora(ate, evento.fuso_horario)
        if d["valido_ate"] is None:
            erros["valido_ate"] = "Data inválida: use dd/mm/aaaa hh:mm"
    return Leitura(erros, d)


@transaction.atomic
def salvar(evento, leitura, usuario, cupom=None):
    """Grava o cupom promocional do evento. Devolve (cupom, erros); a corrida pelo mesmo código vira erro de campo."""
    novo = cupom is None
    if novo:
        cupom = Cupom(origem=Cupom.Origem.PROMOCIONAL, criado_por=usuario, na_pagina=True)
    else:
        cupom = Cupom.objects.select_for_update().get(pk=cupom.pk)  # usos e situação não são sobrescritos
    for campo, valor in leitura.dados.items():
        setattr(cupom, campo, valor)
    try:
        with transaction.atomic():
            cupom.save() if novo else cupom.save(update_fields=[*leitura.dados, "codigo_normalizado", "atualizado_em"])
    except IntegrityError:
        return None, {"codigo": f"O código {cupom.codigo} já existe. Corrija ou gere outro."}
    if novo:
        cupom.eventos.add(evento)
    return cupom, {}
