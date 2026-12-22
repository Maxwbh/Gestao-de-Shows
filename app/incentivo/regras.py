"""Configurações › Regras de incentivo (HU-190): ler, validar e gravar a regra, as cotas e as marcas.

Mudar a regra não muda os eventos já marcados (eles guardam uma cópia). Toda alteração vai para a auditoria.
"""
import re

from django.db import transaction
from django.db.models import Count

from cadastros.models import TipoEntrada
from comum.models import normalizar
from ingressos.servicos import ler_dinheiro
from privacidade.models import RegistroAuditoria

from .models import CotaIncentivo, MarcaIncentivo, RegraIncentivo
from .servicos import copia

CAMPOS = ("nome", "orgao", "norma", "preco_medio_inteiro_max", "valor_por_pessoa_max", "meia_estudante_min",
          "tipo_meia_estudante", "acoes_formativas_pct", "acoes_formativas_min", "acoes_formativas_max",
          "prazo_prestacao_dias", "guarda_anos", "texto_credito")
DINHEIRO = ("preco_medio_inteiro_max", "valor_por_pessoa_max")
PERCENTUAL = ("meia_estudante_min", "acoes_formativas_pct")
INTEIROS = ("acoes_formativas_min", "acoes_formativas_max", "prazo_prestacao_dias", "guarda_anos")
NOVAS = 1  # linhas em branco para nova cota e nova marca


def listar(situacao="ativas"):
    qs = RegraIncentivo.objects.annotate(n_eventos=Count("eventos", distinct=True), n_cotas=Count("cotas", distinct=True)).order_by("nome")
    if situacao == "ativas":
        qs = qs.filter(ativo=True)
    elif situacao == "inativas":
        qs = qs.filter(ativo=False)
    return qs


def _txt(v):
    if v is None:
        return ""
    return f"{v:f}".replace(".", ",") if not isinstance(v, int) else str(v)


def formulario(regra=None):
    d = {k: "" for k in CAMPOS}
    d["exige_classificacao"] = True
    cotas, marcas = [], []
    if regra:
        for k in ("nome", "orgao", "norma", "texto_credito"):
            d[k] = getattr(regra, k)
        for k in DINHEIRO + INTEIROS:
            d[k] = _txt(getattr(regra, k))
        for k in PERCENTUAL:
            d[k] = _txt(getattr(regra, k).normalize()) if getattr(regra, k) is not None else ""
        d["tipo_meia_estudante"] = str(regra.tipo_meia_estudante_id or "")
        d["exige_classificacao"] = regra.exige_classificacao
        cotas = [{"pk": c.pk, "chave": c.chave, "nome": c.nome, "tipo": c.tipo, "limite": c.limite,
                  "percentual": _txt(c.percentual.normalize()), "preco_maximo": _txt(c.preco_maximo),
                  "sobra_para": c.sobra_para.chave if c.sobra_para_id else "", "ativa": c.ativa}
                 for c in regra.cotas.select_related("sobra_para").order_by("ordem", "pk")]
        marcas = [{"pk": m.pk, "nome": m.nome, "imagem": m.imagem, "na_pagina": m.na_pagina, "no_ingresso": m.no_ingresso,
                   "nos_emails": m.nos_emails} for m in regra.marcas.all()]
    cotas += [{"pk": "", "chave": "", "nome": "", "tipo": "gratuita", "limite": "minimo", "percentual": "", "preco_maximo": "",
               "sobra_para": "", "ativa": True} for _ in range(NOVAS)]
    marcas += [{"pk": "", "nome": "", "imagem": None, "na_pagina": True, "no_ingresso": True, "nos_emails": True}
               for _ in range(NOVAS)]
    for n, c in enumerate(cotas):
        c["i"] = n
    for n, m in enumerate(marcas):
        m["i"] = n
    return d, cotas, marcas


def ler(post, files):
    d = {k: post.get(k, "").strip() for k in CAMPOS}
    d["exige_classificacao"] = bool(post.get("exige_classificacao"))
    cotas = []
    for i in post.getlist("cota"):
        p = f"cota-{i}-"
        cotas.append({"pk": post.get(p + "pk", ""), "chave": post.get(p + "chave", "").strip(),
                      "nome": post.get(p + "nome", "").strip(), "tipo": post.get(p + "tipo", "gratuita"),
                      "limite": post.get(p + "limite", "minimo"), "percentual": post.get(p + "percentual", "").strip(),
                      "preco_maximo": post.get(p + "preco_maximo", "").strip(), "sobra_para": post.get(p + "sobra_para", ""),
                      "ativa": bool(post.get(p + "ativa")), "i": i})
    marcas = []
    for i in post.getlist("marca"):
        p = f"marca-{i}-"
        marcas.append({"pk": post.get(p + "pk", ""), "nome": post.get(p + "nome", "").strip(), "arquivo": files.get(p + "imagem"),
                       "remover": bool(post.get(p + "remover")), "na_pagina": bool(post.get(p + "na_pagina")),
                       "no_ingresso": bool(post.get(p + "no_ingresso")), "nos_emails": bool(post.get(p + "nos_emails")),
                       "i": i})
    return d, cotas, marcas


def _pct(texto):
    v = ler_dinheiro(texto)
    return v if v is not None and 0 < v <= 100 else None


def validar(d, cotas, marcas, regra=None):
    e = {}
    v = {}
    if not d["nome"]:
        e["nome"] = "Informe o nome da regra"
    elif RegraIncentivo.objects.filter(nome_normalizado=normalizar(d["nome"])).exclude(pk=getattr(regra, "pk", None)).exists():
        e["nome"] = "Já existe uma regra com este nome"
    for k in DINHEIRO:
        v[k] = ler_dinheiro(d[k]) if d[k] else None
        if d[k] and (v[k] is None or v[k] <= 0):
            e[k] = "Valor inválido"
    for k in PERCENTUAL:
        v[k] = _pct(d[k]) if d[k] else None
        if d[k] and v[k] is None:
            e[k] = "Use um percentual entre 0 e 100"
    for k in INTEIROS:
        v[k] = int(d[k]) if d[k].isdecimal() else None
        if d[k] and v[k] is None:
            e[k] = "Use um número inteiro"
        elif v[k] is not None and v[k] > 32767:  # campos do banco com até 32.767
            e[k] = "Use um número até 32.767"
    if v["acoes_formativas_min"] and v["acoes_formativas_max"] and v["acoes_formativas_min"] > v["acoes_formativas_max"]:
        e["acoes_formativas_max"] = "O máximo precisa ser maior que o mínimo"
    v["tipo_meia_estudante"] = TipoEntrada.objects.filter(pk=d["tipo_meia_estudante"], eh_meia_entrada=True).first() \
        if d["tipo_meia_estudante"].isdecimal() else None
    chaves = set()
    for c in cotas:
        vazia = not (c["nome"] or c["percentual"] or c["chave"])
        if vazia and not c["pk"]:
            c["ignorar"] = True
            continue
        c["chave"] = re.sub(r"[^a-z0-9-]", "", normalizar(c["chave"] or c["nome"]).replace(" ", "-"))[:40]
        erro = ""
        if not c["nome"]:
            erro = "Informe o nome da cota"
        elif c["chave"] in chaves:
            erro = "Duas cotas com o mesmo nome"
        elif _pct(c["percentual"]) is None:
            erro = "Percentual entre 0 e 100"
        elif c["tipo"] == CotaIncentivo.Tipo.PRECO_MAXIMO and not (ler_dinheiro(c["preco_maximo"]) or 0) > 0:
            erro = "Informe o preço máximo"
        if c["tipo"] not in CotaIncentivo.Tipo.values or c["limite"] not in CotaIncentivo.Limite.values:
            erro = "Tipo ou limite inválido"
        chaves.add(c["chave"])
        if erro:
            e[f"cota-{c['i']}"] = erro
    for m in marcas:
        if not m["nome"] and not m["pk"]:
            m["ignorar"] = True
            continue
        if not m["nome"] and not m["remover"]:
            e[f"marca-{m['i']}"] = "Informe o nome da marca"
        elif m["arquivo"]:
            from PIL import Image, UnidentifiedImageError

            from eventos.imagens import FORMATOS
            try:
                with Image.open(m["arquivo"]) as img:
                    formato = img.format
                m["arquivo"].seek(0)
                if formato not in FORMATOS or m["arquivo"].size > 2 * 1024 * 1024:
                    e[f"marca-{m['i']}"] = "Use PNG, JPG ou WebP de até 2 MB"
            except (UnidentifiedImageError, OSError):
                e[f"marca-{m['i']}"] = "Não é uma imagem"
    return v, e


@transaction.atomic
def salvar(d, v, cotas, marcas, usuario, regra=None):
    antes = copia(regra) if regra else None
    novo = regra is None
    regra = regra or RegraIncentivo()
    regra.nome, regra.orgao, regra.norma, regra.texto_credito = d["nome"], d["orgao"], d["norma"], d["texto_credito"]
    regra.exige_classificacao = d["exige_classificacao"]
    for k in DINHEIRO + PERCENTUAL + INTEIROS + ("tipo_meia_estudante",):
        setattr(regra, k, v[k])
    regra.save()
    existentes = {str(c.pk): c for c in regra.cotas.all()}
    por_chave = {}
    for ordem, c in enumerate(x for x in cotas if not x.get("ignorar")):
        obj = existentes.get(c["pk"]) or CotaIncentivo(regra=regra)
        obj.chave, obj.nome, obj.tipo, obj.limite = c["chave"], c["nome"], c["tipo"], c["limite"]
        obj.percentual = _pct(c["percentual"])
        obj.preco_maximo = ler_dinheiro(c["preco_maximo"]) if c["tipo"] == CotaIncentivo.Tipo.PRECO_MAXIMO else None
        obj.ativa, obj.ordem, obj.sobra_para = (c["ativa"] or not c["pk"]), ordem, None
        obj.save()
        por_chave[obj.chave] = (obj, c["sobra_para"])
    for obj, sobra in por_chave.values():
        alvo = por_chave.get(sobra, (None,))[0]
        if alvo and alvo.pk != obj.pk:
            obj.sobra_para = alvo
            obj.save(update_fields=["sobra_para"])
    marcas_existentes = {str(m.pk): m for m in regra.marcas.all()}
    for ordem, m in enumerate(x for x in marcas if not x.get("ignorar")):
        obj = marcas_existentes.get(m["pk"])
        if obj and m["remover"]:
            obj.delete()
            continue
        obj = obj or MarcaIncentivo(regra=regra)
        obj.nome, obj.na_pagina, obj.no_ingresso, obj.nos_emails, obj.ordem = (
            m["nome"], m["na_pagina"], m["no_ingresso"], m["nos_emails"], ordem)
        if m["arquivo"]:
            obj.imagem = m["arquivo"]
        obj.save()
    RegistroAuditoria.objects.create(usuario=usuario, acao="incentivo.regra_" + ("criar" if novo else "alterar"),
                                     objeto_tipo="regra_incentivo", objeto_id=str(regra.pk), antes=antes, depois=copia(regra))
    return regra


def mudar_situacao(regra, ativo, usuario):
    regra.ativo = ativo
    regra.save(update_fields=["ativo", "atualizado_em"])
    RegistroAuditoria.objects.create(usuario=usuario, acao="incentivo.regra_" + ("ativar" if ativo else "inativar"),
                                     objeto_tipo="regra_incentivo", objeto_id=str(regra.pk))


ROTULOS = {"nome": "nome", "orgao": "órgão", "norma": "norma", "preco_medio_inteiro_max": "preço médio da inteira",
           "valor_por_pessoa_max": "valor por pessoa", "meia_estudante_min": "meia de estudante",
           "tipo_meia_estudante": "tipo da meia de estudante", "acoes_formativas_pct": "ações formativas (%)",
           "acoes_formativas_min": "ações formativas (mínimo)", "acoes_formativas_max": "ações formativas (máximo)",
           "prazo_prestacao_dias": "prazo da prestação", "guarda_anos": "guarda dos documentos",
           "texto_credito": "texto de crédito", "exige_classificacao": "classificação indicativa", "cotas": "cotas",
           "marcas": "marcas"}
ACOES = {"incentivo.regra_criar": "Criada", "incentivo.regra_alterar": "Alterada",
         "incentivo.regra_ativar": "Ativada", "incentivo.regra_inativar": "Inativada"}


def historico(regra):
    """Quem mudou o quê e quando, a partir da auditoria (plano de UX, B8)."""
    linhas = []
    for a in (RegistroAuditoria.objects.filter(objeto_tipo="regra_incentivo", objeto_id=str(regra.pk))
              .select_related("usuario").order_by("-em")[:30]):
        antes, depois = a.antes or {}, a.depois or {}
        campos = [ROTULOS[k] for k in ROTULOS if antes and k in depois and antes.get(k) != depois.get(k)]
        linhas.append({"em": a.em, "quem": getattr(a.usuario, "nome", "") or "Sistema", "acao": ACOES.get(a.acao, a.acao),
                       "campos": campos})
    return linhas
