"""Geração de cupons em massa (HU-133).

O lote tem um prefixo, a quantidade (até 10.000) e as regras do cupom; cada código
é de uso único (``limite_usos=1``), no formato ``PREFIXO-XXXXXX`` com letras sem
0/O e 1/I. Os códigos do lote não poluem a lista de cupons: aparecem na seção
Lotes e na busca por código. O CSV traz cada código com a situação, o pedido e a
data de uso.
"""
import io
import secrets

from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.utils import timezone

from comum import datas, planilha
from comum.models import TipoDesconto
from eventos import publicacao
from ingressos.models import TipoIngresso

from . import gestao
from .models import Cupom, LoteCupons, UsoCupom
from .rapido import LETRAS

MAXIMO = 10000
TAMANHO_SUFIXO = 6
LOTE_BULK = 1000

ROTULOS_CSV = {"ativo": "Disponível", "agendado": "Agendado", "pausado": "Pausado", "esgotado": "Usado",
               "usado": "Usado", "expirado": "Expirado", "cancelado": "Cancelado"}


# --- Formulário ---

def formulario(evento=None):
    return {"eventos": [str(evento.pk)] if evento else [], "prefixo": "", "quantidade": "100",
            "tipo_desconto": TipoDesconto.PERCENTUAL, "valor": "10", "vale_para": Cupom.ValePara.INTEIRA_E_MEIA,
            "valido_de": "", "valido_ate": "", "min_ingressos_pedido": "", "max_ingressos_pedido": "", "tipos_ingresso": [],
            "ativo": True}


def ler_post(post):
    f = {c: (post.get(c) or "").strip() for c in (
        "prefixo", "quantidade", "tipo_desconto", "valor", "vale_para", "valido_de", "valido_ate",
        "min_ingressos_pedido", "max_ingressos_pedido")}
    f["eventos"] = post.getlist("eventos")
    f["tipos_ingresso"] = post.getlist("tipos_ingresso")
    f["ativo"] = gestao.ler_ativo(post)
    return f


def validar(form, eventos_permitidos):
    """Mesmas regras do cupom (gestao), sem código, limite, usos por CPF e faixas:
    cada código vale 1 uso."""
    erros, d = {}, {}
    ids = [int(x) for x in form["eventos"] if x.isdecimal()]
    eventos = list(eventos_permitidos.filter(pk__in=ids).order_by("nome"))
    if not eventos:
        erros["eventos"] = "Escolha ao menos um evento"
    prefixo = form["prefixo"].upper()
    if not prefixo:
        erros["prefixo"] = "Informe o prefixo dos códigos, ex.: SORTEIO"
    elif len(prefixo) > 20 or not prefixo.isalnum():
        erros["prefixo"] = "Use até 20 letras ou números, sem espaço"
    elif LoteCupons.objects.filter(prefixo_normalizado=prefixo).exists():
        erros["prefixo"] = f"Já existe um lote com o prefixo {prefixo}. Escolha outro."
    d["prefixo"] = prefixo
    texto = form["quantidade"].replace(".", "")
    d["quantidade"] = int(texto) if texto.isdecimal() else None
    if not d["quantidade"] or d["quantidade"] > MAXIMO:
        erros["quantidade"] = f"Informe de 1 a {MAXIMO:,} códigos".replace(",", ".")
    tipo = form["tipo_desconto"] if form["tipo_desconto"] in dict(gestao.TIPOS) else TipoDesconto.PERCENTUAL
    d["tipo_desconto"] = tipo
    d["valor_desconto"] = gestao._desconto(tipo, form["valor"], erros, "valor")
    d["vale_para"] = form["vale_para"] if form["vale_para"] in Cupom.ValePara.values else Cupom.ValePara.INTEIRA_E_MEIA
    for campo, rotulo in (("valido_de", "Válido de"), ("valido_ate", "Até")):
        d[campo] = None
        if form[campo]:
            d[campo] = datas.ler_data_hora(form[campo], gestao.FUSO)
            if d[campo] is None:
                erros[campo] = f"{rotulo}: data inválida, use dd/mm/aaaa hh:mm"
    if d["valido_de"] and d["valido_ate"] and d["valido_ate"] <= d["valido_de"]:
        erros["valido_ate"] = "O fim da validade precisa ser depois do início"
    d["min_ingressos_pedido"] = gestao._inteiro(form["min_ingressos_pedido"], "min_ingressos_pedido", erros, "Mínimo")
    d["max_ingressos_pedido"] = gestao._inteiro(form["max_ingressos_pedido"], "max_ingressos_pedido", erros, "Máximo")
    if d["min_ingressos_pedido"] and d["max_ingressos_pedido"] and d["max_ingressos_pedido"] < d["min_ingressos_pedido"]:
        erros["max_ingressos_pedido"] = "O máximo precisa ser maior ou igual ao mínimo"
    tipos_ids = [int(x) for x in form["tipos_ingresso"] if x.isdecimal()]
    tipos = list(TipoIngresso.objects.filter(pk__in=tipos_ids, evento__in=eventos).order_by("evento__nome", "ordem"))
    d["ativo"] = form.get("ativo")
    return gestao.Leitura(erros, d, eventos, tipos)


def resumo(leitura):
    d = leitura.dados
    base = gestao.resumo(d | {"limite_usos": None, "faixas": []}, leitura.eventos, leitura.tipos)
    if not base:
        return ""
    base = base.replace(", sem limite de usos", "")
    qtd = d.get("quantidade")
    if not qtd:
        return base
    exemplo = f"{d['prefixo'] or 'PREFIXO'}-K7P2QX"
    numero = f"{qtd:,}".replace(",", ".")
    return f"{numero} códigos de uso único, como {exemplo}: " + base[0].lower() + base[1:]


# --- Geração ---

def _codigos(prefixo, quantidade):
    """Códigos novos, sem repetir no lote nem no banco."""
    novos = set()
    while len(novos) < quantidade:
        faltam = quantidade - len(novos)
        candidatos = {f"{prefixo}-{''.join(secrets.choice(LETRAS) for _ in range(TAMANHO_SUFIXO))}"
                      for _ in range(faltam)} - novos
        lista = list(candidatos)
        for i in range(0, len(lista), LOTE_BULK):
            parte = lista[i:i + LOTE_BULK]
            existentes = set(Cupom.objects.filter(codigo_normalizado__in=parte).values_list("codigo_normalizado", flat=True))
            novos.update(c for c in parte if c not in existentes)
    return sorted(novos)[:quantidade]


@transaction.atomic
def gerar(leitura, usuario):
    """Cria o lote e os códigos. Devolve (lote, erros); prefixo repetido numa corrida vira erro de campo."""
    d = leitura.dados
    try:
        with transaction.atomic():
            lote = LoteCupons.objects.create(prefixo=d["prefixo"], quantidade=d["quantidade"], criado_por=usuario)
    except IntegrityError:
        return None, {"prefixo": f"Já existe um lote com o prefixo {d['prefixo']}. Escolha outro."}
    regras = {c: d[c] for c in ("tipo_desconto", "valor_desconto", "vale_para", "valido_de", "valido_ate",
                                "min_ingressos_pedido", "max_ingressos_pedido")}
    if d.get("ativo") is False:  # switch desligado: códigos nascem pausados (o lote retoma depois)
        regras["situacao"] = Cupom.Situacao.PAUSADO
    cupons = [Cupom(codigo=c, codigo_normalizado=c, origem=Cupom.Origem.PROMOCIONAL, limite_usos=1, lote=lote,
                    criado_por=usuario, **regras) for c in _codigos(d["prefixo"], d["quantidade"])]
    Cupom.objects.bulk_create(cupons, batch_size=LOTE_BULK)
    ids = list(lote.cupons.values_list("pk", flat=True))
    Evs, Tps = Cupom.eventos.through, Cupom.tipos_ingresso.through
    Evs.objects.bulk_create([Evs(cupom_id=i, evento_id=e.pk) for i in ids for e in leitura.eventos], batch_size=LOTE_BULK)
    if leitura.tipos:
        Tps.objects.bulk_create([Tps(cupom_id=i, tipoingresso_id=t.pk) for i in ids for t in leitura.tipos],
                                batch_size=LOTE_BULK)
    exemplo = Cupom.objects.filter(lote=lote).first()
    for evento in leitura.eventos:
        publicacao.auditar(usuario, "cupom.lote_gerar", evento,
                           {"lote": lote.prefixo, "quantidade": lote.quantidade, "desconto": gestao.descricao(exemplo)})
    return lote, {}


# --- Lista, pausa e exportação ---

def lotes_visiveis(eventos_permitidos, evento=""):
    qs = LoteCupons.objects.filter(cupons__eventos__in=eventos_permitidos)
    if evento:
        qs = qs.filter(cupons__eventos__pk=evento)
    return LoteCupons.objects.filter(pk__in=qs.values("pk"))


def linhas(lotes):
    """Uma linha por lote: regras do 1º código e contagens."""
    resultado = []
    contagens = lotes.annotate(
        usados=Count("cupons", filter=Q(cupons__usos_feitos__gt=0)),
        pausados=Count("cupons", filter=Q(cupons__situacao=Cupom.Situacao.PAUSADO, cupons__usos_feitos=0)),
    ).order_by("-criado_em")
    for lote in contagens:
        exemplo = lote.cupons.prefetch_related("eventos").order_by("pk").first()
        if exemplo is None:
            continue
        disponiveis = lote.quantidade - lote.usados - lote.pausados
        resultado.append({
            "lote": lote, "exemplo": exemplo, "descricao": gestao.descricao(exemplo),
            "eventos": [e.nome for e in exemplo.eventos.all()], "usados": lote.usados, "pausados": lote.pausados,
            "disponiveis": disponiveis, "situacao": situacao(lote, exemplo, lote.pausados, lote.usados),
        })
    return resultado


def situacao(lote, exemplo, pausados, usados, agora=None):
    """Situação do lote: pausado quando todos os códigos sem uso estão pausados."""
    agora = agora or timezone.now()
    if usados >= lote.quantidade:
        return "esgotado"
    if pausados and pausados >= lote.quantidade - usados:
        return "pausado"
    if exemplo.valido_ate and exemplo.valido_ate <= agora:
        return "expirado"
    if exemplo.valido_de and exemplo.valido_de > agora:
        return "agendado"
    return "ativo"


@transaction.atomic
def pausar(lote, pausar_, usuario):
    """Pausa (ou retoma) todos os códigos do lote; usos feitos seguem. Devolve quantos mudaram."""
    de, para = (Cupom.Situacao.ATIVO, Cupom.Situacao.PAUSADO) if pausar_ else (Cupom.Situacao.PAUSADO, Cupom.Situacao.ATIVO)
    mudaram = lote.cupons.filter(situacao=de).update(situacao=para, atualizado_em=timezone.now())
    if mudaram:
        exemplo = lote.cupons.order_by("pk").first()
        for evento in exemplo.eventos.all():
            publicacao.auditar(usuario, "cupom.lote_pausar" if pausar_ else "cupom.lote_retomar", evento,
                               {"lote": lote.prefixo, "codigos": mudaram})
    return mudaram


def csv_texto(lote, agora=None):
    """Código; Situação; Pedido; Data de uso (dd/mm/aaaa hh:mm). Reservado = pedido aguardando pagamento."""
    agora = agora or timezone.now()
    usos = {}
    for uso in UsoCupom.objects.filter(cupom__lote=lote).exclude(situacao=UsoCupom.Situacao.DEVOLVIDO) \
            .select_related("pedido").order_by("criado_em"):
        usos.setdefault(uso.cupom_id, uso)
    saida = io.StringIO()
    w = planilha.escritor(saida)
    w.writerow(["Código", "Situação", "Pedido", "Data de uso"])
    for c in lote.cupons.order_by("codigo"):
        uso = usos.get(c.pk)
        if uso:
            rotulo = "Reservado" if uso.situacao == UsoCupom.Situacao.RESERVADO else "Usado"
            w.writerow([c.codigo, rotulo, f"#{uso.pedido.numero}", datas.exibir(uso.criado_em, gestao.FUSO)])
        else:
            w.writerow([c.codigo, ROTULOS_CSV[gestao.situacao(c, agora)], "", ""])
    return "\ufeff" + saida.getvalue()


def exportado(lote, usuario):
    exemplo = lote.cupons.order_by("pk").first()
    for evento in exemplo.eventos.all() if exemplo else []:
        publicacao.auditar(usuario, "cupom.lote_exportar", evento, {"lote": lote.prefixo, "linhas": lote.quantidade})
