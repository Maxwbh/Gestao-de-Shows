"""Ações formativas e lista de presença (HU-196).

A ação é gratuita: inscrição pelo link público ou por uma lista em CSV. A presença é
marcada no painel (celular ou tablet na porta) ou na lista impressa para assinar.
"""
import csv
import io
import math
import re

from django.core import signing
from django.db import IntegrityError, transaction
from django.utils import timezone

from comum import datas, planilha

from .models import AcaoFormativa, Entidade, InscricaoAcao

SAL_LINK = "incentivo.acao"
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
CAMPOS = ("titulo", "data", "hora", "local", "publico_alvo", "vagas", "entidade")
MAX_CSV = 1000


def dados_de(acao=None, fuso=None):
    if acao is None:
        return {k: "" for k in CAMPOS}
    local = timezone.localtime(acao.inicio, datas._fuso(fuso))
    return {"titulo": acao.titulo, "data": local.strftime("%d/%m/%Y"), "hora": local.strftime("%H:%M"), "local": acao.local,
            "publico_alvo": acao.publico_alvo, "vagas": str(acao.vagas), "entidade": str(acao.entidade_id or "")}


def ler(post):
    return {k: post.get(k, "").strip() for k in CAMPOS}


def validar(d, fuso):
    e, v = {}, {}
    if not d["titulo"]:
        e["titulo"] = "Informe o título"
    v["inicio"] = datas.ler_data_hora(f"{d['data']} {d['hora']}", fuso)
    if v["inicio"] is None:
        e["data"] = "Informe a data e a hora (dd/mm/aaaa hh:mm)"
    if not d["local"]:
        e["local"] = "Informe o local"
    v["vagas"] = int(d["vagas"]) if d["vagas"].isdecimal() else 0
    if not 1 <= v["vagas"] <= 5000:
        e["vagas"] = "Informe de 1 a 5000 vagas"
    v["entidade"] = Entidade.objects.filter(pk=d["entidade"]).first() if d["entidade"].isdecimal() else None
    if d["entidade"] and v["entidade"] is None:
        e["entidade"] = "Escolha a entidade"
    return v, e


def salvar(evento, d, v, usuario, acao=None):
    from eventos import publicacao

    nova = acao is None
    acao = acao or AcaoFormativa(evento=evento)
    acao.titulo, acao.local, acao.publico_alvo = d["titulo"], d["local"], d["publico_alvo"]
    acao.inicio, acao.vagas, acao.entidade = v["inicio"], v["vagas"], v["entidade"]
    acao.save()
    publicacao.auditar(usuario, "incentivo.acao_" + ("criar" if nova else "alterar"), evento, {"acao": acao.pk, "titulo": acao.titulo})
    return acao


def numeros(acao):
    inscritos = acao.inscricoes.count()
    return {"inscritos": inscritos, "presentes": acao.inscricoes.filter(presente_em__isnull=False).count(),
            "vagas_livres": max(acao.vagas - inscritos, 0)}


def meta(evento, capacidade=None):
    """Meta da regra: % do público previsto, entre o mínimo e o máximo de pessoas (Rouanet: 10%, de 20 a 500)."""
    from decimal import Decimal

    from .servicos import incentivo_de

    inc = incentivo_de(evento)
    if inc is None or not inc.regra_copia.get("acoes_formativas_pct"):
        return None
    c = inc.regra_copia
    if capacidade is None:
        from eventos.models import Sessao

        capacidade = sum(s.evento_local.capacidade for s in Sessao.objects.filter(evento_local__evento=evento, ativa=True)
                         .select_related("evento_local"))
    valor = math.ceil(Decimal(c["acoes_formativas_pct"]) * capacidade / 100)
    if c.get("acoes_formativas_min"):
        valor = max(valor, c["acoes_formativas_min"])
    if c.get("acoes_formativas_max"):
        valor = min(valor, c["acoes_formativas_max"])
    return valor


def resumo(evento):
    acoes = list(AcaoFormativa.objects.filter(evento=evento).select_related("entidade"))
    linhas = [{"acao": a, **numeros(a)} for a in acoes]
    presentes = sum(li["presentes"] for li in linhas)
    alvo = meta(evento)
    return {"linhas": linhas, "presentes": presentes, "inscritos": sum(li["inscritos"] for li in linhas), "meta": alvo,
            "ok": alvo is None or presentes >= alvo}


def inscrever(acao, nome, email, escola, origem=InscricaoAcao.Origem.LINK):
    """Devolve (inscrição, erro)."""
    nome, email, escola = " ".join(nome.split())[:150], email.strip().lower()[:254], " ".join(escola.split())[:160]
    if not nome:
        return None, "Informe o nome"
    if email and not EMAIL.match(email):
        return None, "E-mail inválido"
    if origem == InscricaoAcao.Origem.LINK and not email:
        return None, "Informe o e-mail"
    with transaction.atomic():
        AcaoFormativa.objects.select_for_update().get(pk=acao.pk)
        if acao.inscricoes.count() >= acao.vagas:
            return None, "As vagas acabaram"
        try:
            with transaction.atomic():
                return InscricaoAcao.objects.create(acao=acao, nome=nome, email=email, escola=escola, origem=origem), ""
        except IntegrityError:
            return None, "Este e-mail já está inscrito"


def importar_csv(acao, arquivo):
    """Lista em CSV (nome; e-mail; escola), com ou sem cabeçalho. Devolve (incluídos, erros por linha)."""
    bruto = arquivo.read(512 * 1024 + 1)
    if len(bruto) > 512 * 1024:
        return 0, ["Arquivo maior que 512 KB"]
    texto = bruto.decode("utf-8-sig", errors="replace")
    separador = ";" if texto.count(";") >= texto.count(",") else ","
    incluidos, erros = 0, []
    for n, linha in enumerate(csv.reader(io.StringIO(texto), delimiter=separador), start=1):
        if n > MAX_CSV:
            erros.append(f"Só as primeiras {MAX_CSV} linhas foram lidas")
            break
        celulas = [c.strip() for c in linha] + ["", "", ""]
        if not any(celulas) or (n == 1 and celulas[0].lower() == "nome"):
            continue
        _, erro = inscrever(acao, celulas[0], celulas[1], celulas[2], origem=InscricaoAcao.Origem.CSV)
        if erro:
            erros.append(f"Linha {n}: {erro}")
        else:
            incluidos += 1
    return incluidos, erros


def marcar_presenca(acao, presentes_pks, agora):
    """Marca quem está na lista enviada e desmarca os outros. Devolve o número de presentes."""
    pks = {int(x) for x in presentes_pks if str(x).isdecimal()}
    acao.inscricoes.filter(pk__in=pks, presente_em__isnull=True).update(presente_em=agora, atualizado_em=agora)
    acao.inscricoes.exclude(pk__in=pks).filter(presente_em__isnull=False).update(presente_em=None, atualizado_em=agora)
    return acao.inscricoes.filter(presente_em__isnull=False).count()


def link(acao):
    from django.conf import settings
    from django.urls import reverse

    return f"{settings.SITE_URL}{reverse('incentivo_pub:acao', args=[signing.dumps(acao.pk, salt=SAL_LINK)])}"


def acao_do_link(chave):
    try:
        pk = signing.loads(chave, salt=SAL_LINK)
    except signing.BadSignature:
        return None
    return AcaoFormativa.objects.select_related("evento").filter(pk=pk).first()


def csv_presenca(acao):
    saida = io.StringIO()
    w = planilha.escritor(saida)
    w.writerow(["Nome", "E-mail", "Escola ou entidade", "Inscrição", "Presença"])
    fuso = acao.evento.fuso_horario
    for i in acao.inscricoes.all():
        w.writerow([i.nome, i.email, i.escola, i.get_origem_display(), datas.exibir(i.presente_em, fuso) if i.presente_em else ""])
    return "\ufeff" + saida.getvalue()


def pdf_lista(acao, gerado_em):
    """Lista de presença para imprimir e assinar."""
    from fpdf import FPDF

    from pedidos.emissao import _latin1

    fuso = acao.evento.fuso_horario
    doc = FPDF(format="A4", unit="mm")
    doc.set_title(_latin1(f"Lista de presença - {acao.titulo}"))
    doc.add_page()
    doc.set_font("Helvetica", "B", 14)
    doc.multi_cell(0, 7, _latin1(f"Lista de presença · {acao.titulo}"), new_x="LMARGIN", new_y="NEXT")
    doc.set_font("Helvetica", "", 10)
    for texto in (acao.evento.nome, f"{datas.exibir(acao.inicio, fuso)} · {acao.local}",
                  f"Público-alvo: {acao.publico_alvo or '-'}" + (f" · {acao.entidade.nome}" if acao.entidade_id else "")):
        doc.multi_cell(0, 5, _latin1(texto), new_x="LMARGIN", new_y="NEXT")
    doc.ln(3)
    doc.set_font("Helvetica", "B", 10)
    for rotulo, largura in (("Nº", 10), ("Nome", 70), ("Escola ou entidade", 50), ("Assinatura", 0)):
        doc.cell(largura, 7, _latin1(rotulo), border=1, new_x="RIGHT" if largura else "LMARGIN", new_y="TOP" if largura else "NEXT")
    doc.set_font("Helvetica", "", 9)
    inscritos = list(acao.inscricoes.all())
    for n in range(max(len(inscritos), acao.vagas if acao.vagas <= 60 else len(inscritos) + 10)):
        i = inscritos[n] if n < len(inscritos) else None
        doc.cell(10, 8, str(n + 1), border=1)
        doc.cell(70, 8, _latin1(i.nome[:40] if i else ""), border=1)
        doc.cell(50, 8, _latin1(i.escola[:28] if i else ""), border=1)
        doc.cell(0, 8, "", border=1, new_x="LMARGIN", new_y="NEXT")
    doc.ln(3)
    doc.set_font("Helvetica", "", 8)
    doc.multi_cell(0, 4, _latin1(f"Gerado em {datas.exibir(gerado_em, fuso)}."), new_x="LMARGIN", new_y="NEXT")
    return bytes(doc.output())
