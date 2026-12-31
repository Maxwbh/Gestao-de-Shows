"""Kits do evento — K01, K02, K03 e emitir sem cobrança (HU-160, 161, 162, 163, 164, 167, HU-035).

- Cadastro (K02): dados, composição (1 cupom por item, por kit vendido) e validade.
  Com vendas, só o nome muda; para outra condição, outro kit (sem lote).
- Cupons (HU-164): na confirmação do pagamento ou na emissão sem cobrança, 1 cupom
  por item, com o prefixo do kit, os usos do item, só na Inteira e com o titular.
  Item com desconto a definir gera o cupom em "Desconto a definir" (não usa: a reserva
  de uso exige situação ativo, e a venda de ingressos não abre com pendência).
- Definir desconto (K03): passa o item e seus cupons para o percentual escolhido.
"""
import logging
import secrets
from dataclasses import dataclass, field
from decimal import Decimal
from urllib.parse import quote

from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import Count, F, Q, Sum
from django.urls import reverse
from django.utils import timezone

from comum import email_html
from comum.models import normalizar
from comunicacao.models import EnvioEmail, ModeloEmail
from contas.models import Usuario
from cupons.models import Cupom
from cupons.rapido import LETRAS
from eventos import publicacao
from eventos.models import JanelaVenda
from ingressos.models import TipoIngresso
from ingressos.servicos import dinheiro, ler_dinheiro
from pedidos.models import ItemPedido, Pedido

from .models import ItemKit, Kit

log = logging.getLogger(__name__)

TIPOS = {"percentual": "%", "valor_ingresso": "R$", "a_definir": "A definir"}
PAGOS = [Pedido.Situacao.CONFIRMADO, Pedido.Situacao.PARCIALMENTE_REEMBOLSADO]
MODELO_CUPONS = {
    "nome": "Cupons do kit",
    "assunto": "Kit confirmado · {seus_cupons} · #{pedido}",
    "corpo": ("Olá, {nome}. {pagamento}\n\n{abertura}\n\n{cupons}\n\nCada uso vale 1 ingresso Inteira, em qualquer "
              "sessão; você pode dividir os usos entre compras. Para compartilhar, envie apenas o código: a outra pessoa "
              "usa com a própria conta.\n\nVer saldo em Meus kits: {meus_kits}\n\n{contato}\n"),
}
MODELO_DEFINIDO = {
    "nome": "Desconto de kit definido",
    "assunto": "{evento}: desconto do seu cupom definido",
    "corpo": "Olá, {nome}.\n\nO desconto do cupom {codigo} do {kit} foi definido: {desconto} em cada uso.\n\n{link}\n",
}


class KitRecusado(Exception):
    pass


def brl(valor):
    return f"R$ {dinheiro(valor)}"


def _pct(valor):
    return f"{valor.normalize():f}".replace(".", ",") + "%"


# --- Leitura ---

def do_evento(evento):
    return Kit.objects.filter(evento=evento, ativo=True).prefetch_related("itens").order_by("criado_em", "pk")


def tem_vendas(kit):
    return ItemPedido.objects.filter(kit=kit).exists()


def preco_inteira(evento):
    tipo = TipoIngresso.objects.filter(evento=evento, ativo=True).order_by("pk").first()
    return tipo.preco_inteira if tipo else None


def venda_ingressos_aberta(evento, agora):
    return publicacao.aberta(evento, publicacao.janela(evento, JanelaVenda.Tipo.INGRESSOS), agora)


def a_venda(kit, agora):
    """(à venda?, motivo quando não está)."""
    evento = kit.evento
    if kit.pausado:
        return False, "Pausado"
    if not publicacao.aberta(evento, publicacao.janela(evento, JanelaVenda.Tipo.KITS), agora):
        return False, "Venda de kits do evento fechada"
    if kit.venda_inicio and agora < kit.venda_inicio:
        return False, f"Abre em {publicacao._dmh(kit.venda_inicio, evento)}"
    if kit.venda_fim and agora >= kit.venda_fim:
        return False, f"Período terminou em {publicacao._dm(kit.venda_fim, evento)}"
    if kit.ocupados >= kit.quantidade_disponivel:
        return False, "Esgotado"
    return True, ""


def texto_item(tipo, valor, usos, inteira=None):
    """'100% (ingresso gratuito) × 5 usos', 'R$ 20,00 por ingresso × 4 usos', 'desconto a definir × 10 usos'."""
    if tipo == "percentual":
        desc = f"{_pct(valor)} (ingresso gratuito)" if valor == 100 else _pct(valor)
    elif tipo == "valor_ingresso":
        desc = f"{brl(valor)} por ingresso"
    else:
        desc = "desconto a definir"
    return f"{desc} × {f'{usos} uso' + ('s' if usos != 1 else '') if usos else 'usos ilimitados'}"


def linha_revisao(n, tipo, valor, usos, inteira=None):
    """Uma linha da tabela de cupons da revisão do kit: cupom, quantidade, desconto e quanto paga a Inteira."""
    if tipo == "percentual":
        desc = "Ingresso gratuito (100%)" if valor == 100 else f"{_pct(valor)} de desconto"
    elif tipo == "valor_ingresso":
        desc = f"{brl(valor)} de desconto"
    else:
        desc = "A definir"
    return {"n": n, "quantidade": f"{usos} uso{'s' if usos != 1 else ''}" if usos else "Ilimitado",
            "desconto": desc, "paga": previa_item(tipo, valor, inteira).replace(" por uso", "")}


def previa_item(tipo, valor, inteira):
    """'Inteira R$ 80,00 → paga R$ 64,00 por uso' (só com ingresso cadastrado e desconto conhecido)."""
    if inteira is None or tipo == "a_definir" or valor is None:
        return ""
    desconto = min(inteira, inteira * valor / 100 if tipo == "percentual" else valor).quantize(Decimal("0.01"))
    return f"Inteira {brl(inteira)} → paga {brl(inteira - desconto)} por uso"


def _numeros(ns):
    """[2] -> 'Cupom 2'; [2, 3] -> 'Cupons 2 e 3'."""
    if len(ns) == 1:
        return f"Cupom {ns[0]}"
    return "Cupons " + ", ".join(str(n) for n in ns[:-1]) + f" e {ns[-1]}"


def desconto_maximo(itens, inteira, problemas=()):
    """Desconto máximo por kit com a Inteira do evento; None se não há Inteira.

    Soma, em cada cupom, o desconto de um uso × a quantidade. Com um cupom a definir ou ilimitado, o máximo
    não existe: o texto diz qual cupom impede a conta, em vez de um valor parcial (pedido do usuário, 29/12/2026)."""
    if problemas:  # cupom com quantidade ou desconto inválido: não calcula com um valor que a revisão recusaria
        return "Não dá para calcular: confira " + "; ".join(f"{o} do Cupom {n}" for n, o in problemas)
    total, a_definir, ilimitados = Decimal("0"), [], []
    for n, (tipo, valor, usos) in enumerate(itens, 1):
        if tipo == "a_definir" or valor is None:
            a_definir.append(n)
        elif not usos:
            ilimitados.append(n)
        elif inteira is not None:
            total += min(inteira, inteira * valor / 100 if tipo == "percentual" else valor) * usos
    # O motivo concreto vem antes da falta do preço da Inteira (3.2ª revisão): "a definir" e "ilimitado" independem dele.
    if a_definir:
        return f"Desconto a definir: {_numeros(a_definir)} sem desconto definido"
    if ilimitados:
        return f"Usos ilimitados: {_numeros(ilimitados)} {'é ilimitado' if len(ilimitados) == 1 else 'são ilimitados'}"
    if inteira is None:
        return None
    return brl(total.quantize(Decimal("0.01")))


def problemas_resumo(f):
    """[(n, 'a quantidade'|'o desconto')] dos cupons que a revisão recusaria, com as regras de validar().
    Rodada de teste do resumo (29/12/2026): com 150% ou quantidade 'abc', o resumo calculava como se valesse."""
    problemas = []
    for n, i in enumerate(f.itens, 1):
        if not i.ilimitado and not (i.usos.isdecimal() and int(i.usos) >= 1):
            problemas.append((n, "a quantidade"))
        if i.tipo in ("percentual", "valor_ingresso"):
            v = ler_dinheiro(i.valor)
            if v is None or v <= 0 or (i.tipo == "percentual" and v > 100):
                problemas.append((n, "o desconto"))
    return problemas


def conta_maximo(itens, inteira):
    """A conta do desconto, cupom a cupom: ['Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00',
    'Cupom 2: desconto a definir × 10']. Vazia com um cupom só e valor calculado (a conta repetiria o total)."""
    if inteira is None:
        return []
    linhas, calculados = [], 0
    for n, (tipo, valor, usos) in enumerate(itens, 1):
        qtd = str(usos) if usos else "ilimitado"
        if tipo == "a_definir" or valor is None:
            linhas.append(f"Cupom {n}: desconto a definir × {qtd}")
            continue
        por_uso = min(inteira, inteira * valor / 100 if tipo == "percentual" else valor)
        desc = f"{valor.normalize():f}% de {brl(inteira)}" if tipo == "percentual" else brl(por_uso)
        if usos:
            calculados += 1
            linhas.append(f"Cupom {n}: {desc} × {usos} = {brl((por_uso * usos).quantize(Decimal('0.01')))}")
        else:
            linhas.append(f"Cupom {n}: {desc} × ilimitado")
    return [] if len(linhas) == 1 and calculados == 1 else linhas


def composicao(kit):
    return " + ".join(texto_item(i.tipo_desconto, i.valor_desconto, i.usos) for i in kit.itens.all())


def linha(kit, agora, inteira):
    vendas = ItemPedido.objects.filter(kit=kit, pedido__situacao__in=PAGOS)
    agg = vendas.aggregate(n=Count("pk"), pago=Sum("valor_final"),
                           sem_cobranca=Count("pk", filter=Q(pedido__origem=Pedido.Origem.SEM_COBRANCA)))
    usos = []
    for n, item in enumerate(kit.itens.all(), 1):
        # Cupom regerado (HU-183): o antigo fica com limite = usos feitos e o novo com o resto; conta os dois.
        c = Cupom.objects.filter(item_kit=item).aggregate(
            n=Count("pk", filter=~Q(situacao=Cupom.Situacao.FINALIZADO)), feitos=Sum("usos_feitos"), limite=Sum("limite_usos"))
        usos.append({"item": item, "n": n, "texto": texto_item(item.tipo_desconto, item.valor_desconto, item.usos),
                     "cupons": c["n"], "feitos": c["feitos"] or 0,
                     "total": None if item.usos is None else (c["limite"] or 0)})
    venda, motivo = a_venda(kit, agora)
    pendentes = [u for u in usos if u["item"].tipo_desconto == "a_definir"]
    return {
        "kit": kit, "preco": brl(kit.preco), "composicao": composicao(kit), "vendidos": agg["n"], "sem_cobranca": agg["sem_cobranca"],
        "pago": brl(agg["pago"] or 0), "usos": usos, "a_venda": venda, "motivo": motivo,
        "pendentes": pendentes, "com_vendas": tem_vendas(kit),
        "maximo": desconto_maximo([(i.tipo_desconto, i.valor_desconto, i.usos) for i in kit.itens.all()], inteira),
    }


def resumo(evento, linhas):
    vendidos = sum(li["vendidos"] for li in linhas)
    todos = Cupom.objects.filter(eventos=evento, origem=Cupom.Origem.KIT)
    cupons = todos.exclude(situacao=Cupom.Situacao.FINALIZADO)
    c = todos.aggregate(n=Count("pk", filter=~Q(situacao=Cupom.Situacao.FINALIZADO)), feitos=Sum("usos_feitos"),
                        limite=Sum("limite_usos", filter=Q(limite_usos__isnull=False)))
    pago = ItemPedido.objects.filter(kit__evento=evento, pedido__situacao__in=PAGOS).aggregate(s=Sum("valor_final"))["s"]
    return {
        "vendidos": vendidos, "disponiveis": sum(li["kit"].quantidade_disponivel for li in linhas),
        "sem_cobranca": sum(li["sem_cobranca"] for li in linhas), "pago": brl(pago or 0),
        "cupons": c["n"], "feitos": c["feitos"] or 0, "limite": c["limite"] or 0,
        "ilimitados": cupons.filter(limite_usos__isnull=True).count(),
        "pendentes": sum(len(li["pendentes"]) for li in linhas),
    }


# --- Formulário (K02) ---

@dataclass
class ItemForm:
    usos: str = ""
    ilimitado: bool = False
    tipo: str = "percentual"
    valor: str = ""
    erro: str = ""
    previa: str = ""
    campo_erro: str = ""  # "usos" ou "valor": o campo marcado com aria-invalid e alvo do link do resumo de erros


@dataclass
class Formulario:
    nome: str = ""
    prefixo: str = ""
    preco: str = ""
    quantidade: str = ""
    descricao: str = ""
    venda_inicio: str = ""
    venda_fim: str = ""
    # "evento" (segue a venda de kits do evento) ou "datas" (próprias): a escolha fica mesmo sem data (3.2ª revisão).
    venda: str = "evento"
    uso: str = "sem_prazo"
    uso_de: str = ""
    uso_ate: str = ""
    itens: list = field(default_factory=lambda: [ItemForm()])


def formulario_do_kit(kit):
    ev = kit.evento
    primeiro = kit.itens.first()
    f = Formulario(
        nome=kit.nome, prefixo=kit.prefixo_codigo, preco=dinheiro(kit.preco), quantidade=str(kit.quantidade_disponivel),
        descricao=kit.descricao, venda_inicio=publicacao._local(kit.venda_inicio, ev), venda_fim=publicacao._local(kit.venda_fim, ev),
        itens=[ItemForm(usos=str(i.usos or ""), ilimitado=i.usos is None, tipo=i.tipo_desconto,
                        valor="" if i.valor_desconto is None else (
                            f"{i.valor_desconto.normalize():f}" if i.tipo_desconto == "percentual" else dinheiro(i.valor_desconto)))
               for i in kit.itens.all()],
    )
    f.venda = "datas" if (kit.venda_inicio or kit.venda_fim) else "evento"
    if primeiro and primeiro.validade != ItemKit.Validade.SEM_PRAZO:
        f.uso, f.uso_de, f.uso_ate = "entre", publicacao._local(primeiro.valido_de, ev), publicacao._local(primeiro.valido_ate, ev)
    return f


def formulario_do_post(post):
    n = min(int(post.get("n_itens", "1")) if post.get("n_itens", "1").isdecimal() else 1, 10)
    # Quantidade 0 ou vazia = ilimitado (pedido do usuário, 29/12/2026); "ilimitado-N" segue aceito.
    itens = [ItemForm(usos=post.get(f"usos-{i}", "").strip(),
                      ilimitado=post.get(f"ilimitado-{i}") == "1" or _sem_limite(post.get(f"usos-{i}", "")),
                      tipo=post.get(f"tipo-{i}", "percentual"), valor=post.get(f"valor-{i}", "").strip()) for i in range(n)]
    # "Segue a venda do evento" descarta as datas que ficaram escondidas no formulário (MS-UX11).
    escolha = post.get("venda")
    datas_proprias = escolha == "datas" or (escolha is None and bool(post.get("venda_inicio") or post.get("venda_fim")))
    return Formulario(
        venda="datas" if datas_proprias else "evento",
        nome=post.get("nome", "").strip()[:120], prefixo=post.get("prefixo", "").strip().upper()[:8],
        preco=post.get("preco", "").strip(), quantidade=post.get("quantidade", "").strip(),
        descricao=post.get("descricao", "").strip()[:2000], venda_inicio=post.get("venda_inicio", "") if datas_proprias else "",
        venda_fim=post.get("venda_fim", "") if datas_proprias else "", uso=post.get("uso", "sem_prazo"),
        uso_de=post.get("uso_de", ""), uso_ate=post.get("uso_ate", ""), itens=itens,
    )


def _sem_limite(texto):
    texto = texto.strip()
    return texto == "" or (texto.isdecimal() and int(texto) == 0)


@dataclass
class Valido:
    nome: str
    prefixo: str
    preco: Decimal
    quantidade: int
    descricao: str
    venda_inicio: object
    venda_fim: object
    valido_de: object
    valido_ate: object
    itens: list  # (tipo, valor Decimal|None, usos int|None)


def _inicio_venda_kits(evento):
    """Início da venda de kits do evento, quando agendado; None se manual ou sem data (não se exige o desconhecido)."""
    from eventos.models import JanelaVenda

    return (JanelaVenda.objects.filter(evento=evento, tipo=JanelaVenda.Tipo.KITS, modo=JanelaVenda.Modo.POR_DATA)
            .exclude(inicio=None).values_list("inicio", flat=True).first())


def validar(evento, f, agora, kit=None):
    """Devolve (Valido|None, erros dict). Marca o erro e a prévia em cada item do formulário."""
    erros = {}
    inteira = preco_inteira(evento)
    if not f.nome:
        erros["nome"] = "Informe o nome do kit."
    elif Kit.objects.filter(evento=evento, ativo=True, nome_normalizado=normalizar(f.nome)).exclude(
            pk=getattr(kit, "pk", None)).exists():
        erros["nome"] = "Já existe um kit com este nome neste evento."
    if kit is not None and tem_vendas(kit):
        return (None if erros else kit), erros  # Só o nome muda.
    if not (3 <= len(f.prefixo) <= 8 and f.prefixo.isalnum() and f.prefixo.isascii()):
        erros["prefixo"] = "Use de 3 a 8 letras ou números, ex.: EXPR26."
    preco = ler_dinheiro(f.preco)
    if preco is None or preco < 0:
        erros["preco"] = "Informe o preço do kit (R$ 0,00 ou mais)."
    quantidade = int(f.quantidade) if f.quantidade.isdecimal() else 0
    if quantidade < 1:
        erros["quantidade"] = "Informe quantos kits estão à venda (1 ou mais)."
    ini, fim = publicacao._ler_data_hora(f.venda_inicio, evento), publicacao._ler_data_hora(f.venda_fim, evento)
    if f.venda == "datas" and not (f.venda_inicio or f.venda_fim):
        erros["venda"] = "Informe o início, o fim ou os dois, ou escolha seguir a venda de kits do evento."
    elif (f.venda_inicio and not ini) or (f.venda_fim and not fim) or (ini and fim and fim <= ini):
        erros["venda"] = "O fim da venda do kit precisa ser depois do início."
    ultima = max(((s.termino or s.inicio) for s in publicacao._sessoes(evento)), default=None)
    # Decisão do usuário (29/12/2026): a venda do kit não passa da última sessão. Evento sem data não tem limite;
    # kit já vendido só muda o nome, então não é barrado por datas gravadas antes da regra.
    if "venda" not in erros and ultima and not (kit is not None and tem_vendas(kit)) and (
            (fim and fim > ultima) or (ini and ini >= ultima)):
        erros["venda"] = f"A venda do kit não pode passar da última sessão ({publicacao._dmh(ultima, evento)})."
    de = ate = None
    if f.uso == "entre":
        de, ate = publicacao._ler_data_hora(f.uso_de, evento), publicacao._ler_data_hora(f.uso_ate, evento)
        if not (de or ate) or (f.uso_de and not de) or (f.uso_ate and not ate):
            erros["uso"] = "Informe o início, o fim ou os dois."
        elif de and ate and ate <= de:
            erros["uso"] = "O fim do uso precisa ser depois do início."
        elif ate and ultima and ate > ultima:
            erros["uso"] = f"O uso não pode terminar depois da última sessão ({publicacao._dmh(ultima, evento)})."
        elif ate and "venda" not in erros and (inicio_venda := ini or _inicio_venda_kits(evento)) and ate <= inicio_venda:
            # 3.2ª revisão: uso até 16/02 com a venda do kit abrindo em 01/03 passava. Só compara com data conhecida.
            erros["uso"] = (f"O uso dos cupons termina antes de a venda do kit começar ({publicacao._dmh(inicio_venda, evento)}). "
                            "Escolha um fim de uso depois do início da venda.")
    itens = []
    aberta = venda_ingressos_aberta(evento, agora)
    for item in f.itens:
        item.erro = item.previa = item.campo_erro = ""
        usos = None
        if not item.ilimitado:
            usos = int(item.usos) if item.usos.isdecimal() else 0
            if usos < 1:
                item.erro, item.campo_erro = "Informe os usos em números (0 ou vazio = ilimitado).", "usos"
        valor = None
        if item.tipo == "a_definir":
            if aberta:
                item.erro, item.campo_erro = ("Desconto a definir: a venda de ingressos deste evento já está aberta; "
                                              "informe o %."), "tipo"
        elif item.tipo == "percentual":
            valor = ler_dinheiro(item.valor)
            if valor is None or not (0 < valor <= 100):
                item.erro, item.campo_erro, valor = "Informe um percentual maior que 0 e até 100.", "valor", None
        elif item.tipo == "valor_ingresso":
            valor = ler_dinheiro(item.valor)
            if valor is None or valor <= 0:
                item.erro, item.campo_erro, valor = "Informe o valor em R$ por ingresso.", "valor", None
        else:
            item.erro, item.campo_erro = "Escolha o tipo de desconto.", "tipo"
        item.previa = previa_item(item.tipo, valor, inteira)
        itens.append((item.tipo, valor, usos))
    if not f.itens:
        erros["itens"] = "O kit precisa de ao menos 1 cupom."
    elif any(i.erro for i in f.itens):
        erros["itens"] = "Corrija os cupons marcados."
    if erros:
        return None, erros
    return Valido(f.nome, f.prefixo, preco, quantidade, f.descricao, ini, fim, de, ate, itens), erros


def texto_venda(f):
    """Período de venda do kit como o produtor escolheu: datas próprias (uma ou as duas) ou a venda do evento."""
    if f.venda_inicio and f.venda_fim:
        return f"{f.venda_inicio} a {f.venda_fim}"
    if f.venda_inicio:
        return f"A partir de {f.venda_inicio}"
    if f.venda_fim:
        return f"Até {f.venda_fim}"
    return "Segue a venda de kits do evento"


def texto_uso(f):
    """Período de uso dos cupons, no mesmo padrão da venda: 'X a Y', 'A partir de X', 'Até Y'."""
    if f.uso != "entre" or not (f.uso_de or f.uso_ate):
        return "Até o fim da venda de ingressos"
    if f.uso_de and f.uso_ate:
        return f"{f.uso_de} a {f.uso_ate}"
    return f"A partir de {f.uso_de}, até o fim da venda de ingressos" if f.uso_de else f"Até {f.uso_ate}"


def resumo_formulario(evento, f, agora):
    """Coluna Resumo do kit (K02), recalculada a cada envio, mesmo com erros."""
    inteira = preco_inteira(evento)
    itens = []
    for i in f.itens:
        usos = None if i.ilimitado else (int(i.usos) if i.usos.isdecimal() else None)
        valor = ler_dinheiro(i.valor) if i.tipo != "a_definir" else None
        itens.append((i.tipo, valor, usos))
    n = len(f.itens)
    problemas = problemas_resumo(f)
    ruins = {n for n, _ in problemas}
    textos = [texto_item(t, v, u) for n, (t, v, u) in enumerate(itens, 1)
              if n not in ruins and (t == "a_definir" or v is not None)]
    quantidade = int(f.quantidade) if f.quantidade.isdecimal() else None
    preco = ler_dinheiro(f.preco)
    janela = publicacao.janela(evento, JanelaVenda.Tipo.INGRESSOS)
    return {
        "cupons": n, "composicao": " + ".join(textos) or "—",
        "linhas": [linha_revisao(n, t, v, u, inteira) for n, (t, v, u) in enumerate(itens, 1)
                   if n not in ruins and (t == "a_definir" or v is not None)],
        "codigo": f"{f.prefixo or 'PREFIXO'}-XXXXX",
        "preco": brl(preco) if preco is not None else "—",
        "potencial": brl(preco * quantidade) if preco is not None and quantidade else "",
        "quantidade": quantidade,
        "maximo": desconto_maximo(itens, inteira, problemas), "conta": [] if problemas else conta_maximo(itens, inteira),
        "cupons_com_problema": ruins,
        "inteira": brl(inteira) if inteira is not None else None,
        "venda": texto_venda(f),
        "uso": texto_uso(f),
        "ingressos_abertos": venda_ingressos_aberta(evento, agora),
        "ingressos_em": publicacao._dmh(janela.inicio, evento) if janela and janela.inicio and not janela.estado_manual else "",
        "a_definir": any(t == "a_definir" for t, _, _ in itens),
    }


def _validade(de, ate):
    if de and ate:
        return ItemKit.Validade.ENTRE
    if de:
        return ItemKit.Validade.A_PARTIR
    if ate:
        return ItemKit.Validade.ATE
    return ItemKit.Validade.SEM_PRAZO


@transaction.atomic
def salvar(evento, v, usuario, kit=None):
    """Cria ou atualiza. Kit com vendas: só o nome."""
    if kit is not None:
        kit = Kit.objects.select_for_update().get(pk=kit.pk)  # a venda que chega durante a edição não é sobrescrita
    if kit is not None and tem_vendas(kit):
        antes = kit.nome
        kit.nome = v.nome if isinstance(v, Valido) else v
        kit.save(update_fields=["nome", "nome_normalizado", "atualizado_em"])
        publicacao.auditar(usuario, "kit.renomear", evento, {"kit": kit.pk, "nome": kit.nome}, {"nome": antes})
        return kit
    novo = kit is None
    kit = kit or Kit(evento=evento)
    for campo, valor in (("nome", v.nome), ("prefixo_codigo", v.prefixo), ("preco", v.preco),
                         ("quantidade_disponivel", v.quantidade), ("descricao", v.descricao),
                         ("venda_inicio", v.venda_inicio), ("venda_fim", v.venda_fim)):
        setattr(kit, campo, valor)
    if novo:
        kit.save()
    else:
        kit.save(update_fields=["nome", "nome_normalizado", "prefixo_codigo", "preco", "quantidade_disponivel", "descricao",
                                "venda_inicio", "venda_fim", "atualizado_em"])
    kit.itens.all().delete()
    for ordem, (tipo, valor, usos) in enumerate(v.itens):
        ItemKit.objects.create(kit=kit, ordem=ordem, usos=usos, tipo_desconto=tipo, valor_desconto=valor,
                               validade=_validade(v.valido_de, v.valido_ate), valido_de=v.valido_de, valido_ate=v.valido_ate)
    publicacao.auditar(usuario, "kit.criar" if novo else "kit.editar", evento,
                       {"kit": kit.pk, "nome": kit.nome, "preco": str(kit.preco), "quantidade": kit.quantidade_disponivel,
                        "composicao": composicao(kit)})
    return kit


def pausar(kit, pausar_, usuario):
    Kit.objects.filter(pk=kit.pk).update(pausado=pausar_, atualizado_em=timezone.now())
    publicacao.auditar(usuario, "kit.pausar" if pausar_ else "kit.retomar", kit.evento, {"kit": kit.pk, "nome": kit.nome})


@transaction.atomic
def duplicar(kit, usuario):
    nome, n = f"Cópia de {kit.nome}"[:120], 2
    while Kit.objects.filter(evento=kit.evento, ativo=True, nome_normalizado=normalizar(nome)).exists():
        nome, n = f"Cópia {n} de {kit.nome}"[:120], n + 1
    copia = Kit.objects.create(evento=kit.evento, nome=nome, descricao=kit.descricao, preco=kit.preco,
                               quantidade_disponivel=kit.quantidade_disponivel, venda_inicio=kit.venda_inicio,
                               venda_fim=kit.venda_fim, pausado=True, prefixo_codigo=kit.prefixo_codigo, duplicado_de=kit)
    for i in kit.itens.all():
        ItemKit.objects.create(kit=copia, ordem=i.ordem, usos=i.usos, tipo_desconto=i.tipo_desconto,
                               valor_desconto=i.valor_desconto, desconto_extra=i.desconto_extra, validade=i.validade,
                               valido_de=i.valido_de, valido_ate=i.valido_ate)
    publicacao.auditar(usuario, "kit.duplicar", kit.evento, {"kit": copia.pk, "de": kit.pk, "nome": nome})
    return copia


# --- Cupons do kit (HU-164) ---

def _codigo(prefixo):
    return f"{prefixo}-" + "".join(secrets.choice(LETRAS) for _ in range(5))


def gerar_cupons(item_pedido, criado_por=None):
    """1 cupom por item do kit. Idempotente: não gera de novo para o mesmo kit vendido."""
    if Cupom.objects.filter(kit_vendido=item_pedido).exists():
        return list(Cupom.objects.filter(kit_vendido=item_pedido).order_by("pk"))
    kit = Kit.objects.get(pk=item_pedido.kit_id)
    titular = item_pedido.pedido.comprador
    cupons = []
    for item in kit.itens.all():
        for _ in range(10):
            try:
                with transaction.atomic():
                    cupom = Cupom.objects.create(
                        codigo=_codigo(kit.prefixo_codigo), origem=Cupom.Origem.KIT,
                        situacao=Cupom.Situacao.DESCONTO_A_DEFINIR if item.tipo_desconto == "a_definir" else Cupom.Situacao.ATIVO,
                        tipo_desconto=item.tipo_desconto, valor_desconto=item.valor_desconto,
                        vale_para=Cupom.ValePara.SO_INTEIRA, limite_usos=item.usos,
                        valido_de=item.valido_de, valido_ate=item.valido_ate,
                        kit_vendido=item_pedido, item_kit=item, titular=titular, criado_por=criado_por,
                    )
                    cupom.eventos.add(kit.evento)
                break
            except IntegrityError:
                continue
        else:
            raise KitRecusado("Não foi possível gerar um código livre. Tente de novo.")
        cupons.append(cupom)
    return cupons


def _modelo(codigo, padrao):
    modelo, _ = ModeloEmail.objects.get_or_create(codigo=codigo, defaults={**padrao, "corpo_padrao": padrao["corpo"], "sistema": True})
    return modelo


def _preencher(texto, valores):
    for chave, valor in valores.items():
        texto = texto.replace("{" + chave + "}", str(valor))
    return texto


def _enviar(modelo, chave, para, valores, evento, pedido=None, usuario=None, anexos=()):
    """Um envio por chave, com a linha travada: dois workers não mandam o mesmo e-mail."""
    assunto = _preencher(modelo.assunto, valores)[:200]
    envio, _ = EnvioEmail.objects.get_or_create(
        chave_idempotencia=chave[:120],
        defaults={"modelo": modelo, "destinatario_email": para, "evento": evento, "pedido": pedido, "usuario": usuario,
                  "assunto": assunto},
    )
    with transaction.atomic():
        envio = EnvioEmail.objects.select_for_update().get(pk=envio.pk)
        if envio.situacao == EnvioEmail.Situacao.ENVIADO:
            return True
        if envio.situacao == EnvioEmail.Situacao.CANCELADO:
            return False
        envio.tentativas += 1
        try:
            mensagem = email_html.mensagem(assunto, _preencher(modelo.corpo, valores), to=[envio.destinatario_email])
            for anexo in anexos:  # (nome, conteúdo, tipo): o .ics do adiamento e do cancelamento (HU-045)
                mensagem.attach(*anexo)
            if not mensagem.send():
                raise RuntimeError("o transporte não aceitou a mensagem")
        except Exception as erro:  # noqa: BLE001 — fica registrado; a varredura tenta de novo
            log.warning("email_falhou envio=%s erro=%s", envio.pk, type(erro).__name__)
            envio.situacao, envio.erro = EnvioEmail.Situacao.FALHOU, f"{type(erro).__name__}: {erro}"[:2000]
            envio.save(update_fields=["situacao", "erro", "tentativas"])
            return False
        envio.situacao, envio.erro, envio.enviado_em = EnvioEmail.Situacao.ENVIADO, "", timezone.now()
        envio.save(update_fields=["situacao", "erro", "enviado_em", "tentativas"])
    return True


def _link(evento, codigo=""):
    pagina = f"{settings.SITE_URL}{reverse('pagina_evento', args=[evento.slug])}"
    return f"{pagina}?cupom={quote(codigo)}" if codigo else pagina


def _contato():
    from pedidos.emissao import contato

    return contato()


def _usos(n):
    return f"{n} uso{'s' if n != 1 else ''}"


def _texto_cupom(c):
    """Linha do cupom no e-mail: desconto e o saldo (não o limite original), no singular quando é 1."""
    if c.limite_usos is None:
        usos = "usos ilimitados"
    else:
        restam = max(c.limite_usos - c.usos_feitos, 0)
        usos = f"{_usos(restam)} disponíve{'is' if restam != 1 else 'l'}" if restam != c.limite_usos else _usos(c.limite_usos)
    if c.situacao == Cupom.Situacao.DESCONTO_A_DEFINIR:
        return f"- {c.codigo}: desconto a definir · {usos}"
    if c.tipo_desconto == "percentual":
        desconto = f"{_pct(c.valor_desconto)} de desconto na Inteira" + (" (gratuito)" if c.valor_desconto >= 100 else "")
    else:
        desconto = f"{brl(c.valor_desconto)} de desconto na Inteira"
    return f"- {c.codigo}: {desconto} · {usos}"


def _linha_cupom(c, evento, aberta):
    """O cupom e o que fazer com ele agora: só o cupom usável na venda aberta leva o link de compra."""
    from .compra import situacao_cupom

    situacao = situacao_cupom(c)
    if situacao == "Disponível" and aberta:
        return f"{_texto_cupom(c)}\n  Usar cupom {c.codigo}: {_link(evento, c.codigo)}", True
    if situacao == "Desconto a definir":
        return f"{_texto_cupom(c)}\n  O desconto deste cupom ainda será informado por e-mail.", False
    if situacao != "Disponível":
        return f"{_texto_cupom(c)}\n  Situação: {situacao.lower()}.", False
    return _texto_cupom(c), False


def enviar_cupons(pedido_id, reenvio=""):
    """E-mail com os cupons de cada kit do pedido para o titular. ``reenvio`` (chave nova) manda de novo (HU-175)."""
    pedido = Pedido.objects.select_related("comprador").get(pk=pedido_id)
    ok = True
    for item in pedido.itens.filter(tipo=ItemPedido.Tipo.KIT).select_related("kit__evento"):
        evento = item.kit.evento
        cupons = list(Cupom.objects.filter(kit_vendido=item).exclude(situacao=Cupom.Situacao.FINALIZADO).order_by("pk"))
        if not cupons:
            continue
        from .compra import abertura_ingressos

        aberta = venda_ingressos_aberta(evento, timezone.now())
        if aberta:
            abertura = "A venda de ingressos está aberta: escolha um cupom para comprar."
        else:
            data = abertura_ingressos(evento)
            abertura = (f"A venda de ingressos abre em {data}." if data else "A venda de ingressos ainda não abriu.") + \
                " Avisaremos por e-mail quando você puder usar os cupons."
        if pedido.origem == Pedido.Origem.SEM_COBRANCA:
            pagamento = f"Seu {item.kit.nome} ({evento.nome}) foi emitido sem cobrança."
        elif not item.valor_final:
            pagamento = f"Seu {item.kit.nome} ({evento.nome}) está confirmado, sem custo."
        else:
            pagamento = f"Recebemos {brl(item.valor_final)} pelo {item.kit.nome} ({evento.nome})."
        # Cada cupom com o próprio estado; o link de compra só no cupom que já pode ser usado.
        linhas = [_linha_cupom(c, evento, aberta) for c in cupons]
        usavel = next((c for c, (_, ok) in zip(cupons, linhas, strict=True) if ok), None)
        meus = settings.SITE_URL + reverse("pedidos:meus_kits")
        valores = {"nome": pedido.comprador.nome, "kit": item.kit.nome, "evento": evento.nome,
                   "cupons": "\n".join(t for t, _ in linhas), "abertura": abertura, "pagamento": pagamento,
                   "meus_kits": meus, "pedido": pedido.numero, "contato": _contato(),
                   "seus_cupons": "Seu cupom" if len(cupons) == 1 else f"Seus {len(cupons)} cupons",
                   # Modelos antigos usam {link}: o 1º cupom usável, ou Meus kits (nunca um código que não vale).
                   "link": _link(evento, usavel.codigo) if usavel else meus}
        chave = f"kit:{item.pk}:cupons" + (f":reenvio:{reenvio}" if reenvio else "")
        ok &= _enviar(_modelo(ModeloEmail.Codigo.CUPONS_DO_KIT, MODELO_CUPONS), chave, pedido.comprador.email, valores, evento,
                      pedido=pedido, usuario=pedido.comprador)
    return ok


# --- Emitir sem cobrança (HU-035, HU-163) ---

def conta_do_comprador(email):
    email = (email or "").strip().lower()
    return Usuario.objects.filter(email__iexact=email, is_active=True).first() if email else None


def emitir_sem_cobranca(kit, titular, usuario, agora):
    """Pedido de kit confirmado por R$ 0,00, cupons gerados e e-mail ao titular. Conta como vendido."""
    from pedidos.compra import _novo_numero

    with transaction.atomic():
        if not Kit.objects.filter(pk=kit.pk, ocupados__lt=F("quantidade_disponivel")).update(ocupados=F("ocupados") + 1):
            raise KitRecusado(f"{kit.nome} esgotado: não há kit disponível para emitir.")
        pedido = Pedido.objects.create(
            numero=_novo_numero(), tipo=Pedido.Tipo.KITS, origem=Pedido.Origem.SEM_COBRANCA, comprador=titular,
            situacao=Pedido.Situacao.CONFIRMADO, reserva_expira_em=agora, confirmado_em=agora, emitido_por=usuario,
            subtotal=kit.preco, desconto=kit.preco, total=0,
        )
        item = ItemPedido.objects.create(pedido=pedido, tipo=ItemPedido.Tipo.KIT, kit=kit, preco_unitario=kit.preco,
                                         desconto=kit.preco, valor_final=0)
        cupons = gerar_cupons(item, criado_por=usuario)
        publicacao.auditar(usuario, "kit.emitir_sem_cobranca", kit.evento,
                           {"kit": kit.pk, "pedido": pedido.numero, "titular": titular.email,
                            "cupons": [c.codigo for c in cupons]})
    enviado = enviar_cupons(pedido.pk)
    return pedido, cupons, enviado


# --- Definir desconto (K03, HU-162) ---

def opcoes_definir(item, agora):
    evento = item.kit.evento
    janela = publicacao.janela(evento, JanelaVenda.Tipo.INGRESSOS)
    cupons = Cupom.objects.filter(item_kit=item, situacao=Cupom.Situacao.DESCONTO_A_DEFINIR)
    agg = cupons.aggregate(n=Count("pk"), usos=Sum("limite_usos"))
    prazo = (janela.inicio if janela and janela.inicio and not janela.estado_manual and janela.modo == JanelaVenda.Modo.POR_DATA
             else None)
    return {"cupons": agg["n"], "usos": agg["usos"] or 0, "ilimitado": item.usos is None,
            "prazo": publicacao._dmh(prazo, evento) if prazo else "", "dias": (prazo - agora).days if prazo and prazo > agora else None,
            "inteira": preco_inteira(evento)}


def definir_desconto(item, valor, usuario):
    """Passa o item e os cupons dele de 'a definir' para o percentual. Avisa os titulares."""
    evento = item.kit.evento
    with transaction.atomic():
        item = ItemKit.objects.select_for_update().select_related("kit").get(pk=item.pk)
        if item.tipo_desconto != "a_definir":
            raise KitRecusado("O desconto deste cupom já foi definido.")
        agora = timezone.now()
        ItemKit.objects.filter(pk=item.pk).update(tipo_desconto="percentual", valor_desconto=valor,
                                                  desconto_definido_em=agora, desconto_definido_por=usuario)
        cupons = list(Cupom.objects.filter(item_kit=item, situacao=Cupom.Situacao.DESCONTO_A_DEFINIR)
                      .select_related("titular"))
        Cupom.objects.filter(pk__in=[c.pk for c in cupons]).update(
            situacao=Cupom.Situacao.ATIVO, tipo_desconto="percentual", valor_desconto=valor)
        # Pix Automático com parcela em atraso (HU-184): o cupom definido agora nasce suspenso, como os outros do kit.
        from pagamentos.models import ParcelaPix

        atrasados = ParcelaPix.objects.filter(situacao=ParcelaPix.Situacao.EM_ATRASO).values("recorrencia__pedido_id")
        Cupom.objects.filter(pk__in=[c.pk for c in cupons], kit_vendido__pedido_id__in=atrasados).update(
            situacao=Cupom.Situacao.SUSPENSO)
        publicacao.auditar(usuario, "kit.definir_desconto", evento,
                           {"kit": item.kit_id, "item": item.pk, "valor": str(valor), "cupons": len(cupons)},
                           {"tipo_desconto": "a_definir"})
    modelo = _modelo(ModeloEmail.Codigo.DESCONTO_KIT_DEFINIDO, MODELO_DEFINIDO)
    for c in cupons:
        _enviar(modelo, f"kit:definido:{c.pk}", c.titular.email,
                {"nome": c.titular.nome, "codigo": c.codigo, "kit": item.kit.nome, "evento": evento.nome,
                 "desconto": _pct(valor), "link": _link(evento, c.codigo)}, evento, usuario=c.titular)
    return len(cupons)


def vendas(kit, titular=""):
    """Pedidos do kit (HU-167): titular, data, situação e usos dos cupons. ``titular`` filtra por nome ou e-mail."""
    itens = (ItemPedido.objects.filter(kit=kit).select_related("pedido__comprador")
             .exclude(pedido__situacao__in=[Pedido.Situacao.RESERVADO, Pedido.Situacao.EXPIRADO])
             .order_by("-pedido__criado_em"))
    if titular:
        itens = itens.filter(Q(pedido__comprador__nome__icontains=titular) | Q(pedido__comprador__email__icontains=titular))
    linhas = []
    for i in itens:
        p = i.pedido
        if p.origem == Pedido.Origem.SEM_COBRANCA:
            situacao = "Sem cobrança"
        elif p.situacao in PAGOS:
            situacao = "Pago"
        elif p.situacao == Pedido.Situacao.AGUARDANDO_PAGAMENTO:
            situacao = "Aguardando pagamento"
        else:
            situacao = p.get_situacao_display()
        cupons = list(Cupom.objects.filter(kit_vendido=i).order_by("pk"))
        linhas.append({"pedido": p, "titular": p.comprador, "situacao": situacao, "cupons": cupons,
                       # Reenviar o e-mail dos cupons (HU-167, HU-175): só pedido confirmado e com código válido.
                       "reenviar": situacao in ("Pago", "Sem cobrança")
                       and any(c.situacao != Cupom.Situacao.FINALIZADO for c in cupons)})
    return linhas


def csv_vendas(kit, linhas, fuso):
    """CSV das vendas do kit (HU-167), na mesma ordem e com o mesmo filtro da tela."""
    import io

    from comum import datas, planilha

    saida = io.StringIO()
    w = planilha.escritor(saida)
    w.writerow(["Pedido", "Titular", "E-mail", "Data", "Situação", "Cupom", "Desconto", "Usos feitos", "Limite de usos",
                "Situação do cupom"])
    for v in linhas:
        base = [f"#{v['pedido'].numero}", v["titular"].nome, v["titular"].email,
                datas.exibir(v["pedido"].criado_em, fuso), v["situacao"]]
        if not v["cupons"]:
            w.writerow([*base, "", "", "", "", ""])
        for c in v["cupons"]:
            w.writerow([*base, c.codigo, _desconto_cupom(c), c.usos_feitos,
                        "ilimitado" if c.limite_usos is None else c.limite_usos, c.get_situacao_display()])
    return "\ufeff" + saida.getvalue()


def _desconto_cupom(c):
    from cupons.gestao import texto_desconto

    if c.situacao == Cupom.Situacao.DESCONTO_A_DEFINIR or c.valor_desconto is None and c.tipo_desconto != "gratuito":
        return "Desconto a definir"
    return texto_desconto(c.tipo_desconto, c.valor_desconto)
