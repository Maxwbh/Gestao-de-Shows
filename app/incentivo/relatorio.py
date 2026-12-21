"""Relatório de democratização de acesso (HU-195) e aviso do prazo da prestação de contas.

O sistema não envia nada ao Salic: o produtor baixa o PDF e o CSV e faz o upload.
"""
import csv
import io
import logging
from dataclasses import dataclass, field
from datetime import timedelta

from django.conf import settings
from django.core.mail import EmailMessage
from django.urls import reverse
from django.utils import timezone

from comum import datas
from pedidos.carrinho import brl
from pedidos.models import Ingresso

from . import acoes as ac
from . import entidades as ent
from . import servicos as sv
from .models import EventoIncentivado, LoteCortesia, MedidaAcesso

log = logging.getLogger(__name__)

MODELO_PRAZO = {
    "nome": "Prazo da prestação de contas (incentivo)",
    "assunto": "Prestação de contas de {evento}: faltam {dias} dias",
    "corpo": ("Olá.\n\nO prazo da prestação de contas de {evento} ({lei}, projeto {projeto}) termina em {prazo}, "
              "daqui a {dias} dias.\n\nO relatório de democratização de acesso, com o plano por cotas, os borderôs, "
              "as cortesias das entidades e as ações formativas, está em:\n{link}\n\n"
              "O sistema não envia nada ao Salic: baixe o PDF e o CSV e faça o upload no sistema da lei.\n"),
}


@dataclass
class Parte:
    titulo: str
    plano: object
    meias: list = field(default_factory=list)
    presentes: int = 0
    fora: list = field(default_factory=list)


@dataclass
class Relatorio:
    evento: object
    inc: object
    partes: list
    total: Parte
    lotes: list
    medidas: dict
    acoes: dict
    prazo: object = None
    dias_restantes: int | None = None
    borderos: list = field(default_factory=list)


def _meias(plano):
    contagem = {}
    for item in plano.itens:
        if item.valor_final > 0 and item.tipo_entrada_id and item.tipo_entrada.eh_meia_entrada:
            contagem[item.tipo_entrada.nome] = contagem.get(item.tipo_entrada.nome, 0) + 1
    return sorted(contagem.items())


def _fora(plano, agora):
    """Itens fora da regra, com o motivo."""
    lista = [f"{x.nome}: {x.realizado} emitidos para {'o mínimo de' if x.limite == 'minimo' else 'o máximo de'} {x.meta}."
             for x in plano.cotas if not x.ok]
    if plano.preco_medio is not None and plano.preco_medio_max is not None and plano.preco_medio > plano.preco_medio_max:
        lista.append(f"Preço médio do inteiro de {brl(plano.preco_medio)} acima do teto de {brl(plano.preco_medio_max)}.")
    if plano.meia_min is not None and plano.vendidos and plano.meia_pct < plano.meia_min:
        lista.append(f"Meia de estudante em {str(plano.meia_pct).replace('.', ',')}% dos vendidos, abaixo do mínimo de "
                     f"{plano.meia_min.normalize():f}%.".replace(".%", "%"))
    return lista


def _parte(titulo, plano, agora):
    presentes = sum(1 for i in plano.itens if getattr(i, "ingresso", None) and i.ingresso.situacao == Ingresso.Situacao.USADO)
    return Parte(titulo=titulo, plano=plano, meias=_meias(plano), presentes=presentes, fora=_fora(plano, agora))


def prazo(evento, inc=None):
    """Fim da última sessão + dias da regra. None sem sessões ou sem prazo na regra."""
    from eventos.models import Sessao

    inc = inc or sv.incentivo_de(evento)
    dias = inc.regra_copia.get("prazo_prestacao_dias") if inc else None
    sessoes = list(Sessao.objects.filter(evento_local__evento=evento, ativa=True))
    if not dias or not sessoes:
        return None
    fim = max(s.termino or s.inicio for s in sessoes)
    return fim + timedelta(days=dias)


def montar(evento, agora):
    inc = sv.incentivo_de(evento)
    plano = sv.plano(evento)
    fuso = evento.fuso_horario
    partes = [_parte(datas.exibir(p.sessoes[0].inicio, fuso), p, agora) for p in plano.por_sessao]
    total = _parte("Total do evento", plano, agora)
    if not partes:
        partes = [_parte(datas.exibir(plano.sessoes[0].inicio, fuso), plano, agora)] if plano.sessoes else []
    lotes = [{"lote": lote, **ent.numeros(lote)} for lote in
             LoteCortesia.objects.filter(evento=evento)
             .select_related("entidade", "sessao", "evento__incentivo").order_by("sessao__inicio", "pk")]
    medidas = {t: list(MedidaAcesso.objects.filter(evento=evento, tipo=t).select_related("sessao"))
               for t in MedidaAcesso.Tipo.values}
    fim = prazo(evento, inc)
    r = Relatorio(evento=evento, inc=inc, partes=partes, total=total, lotes=lotes, medidas=medidas, acoes=ac.resumo(evento),
                  prazo=fim, dias_restantes=(fim - agora).days if fim else None)
    bordero = reverse("eventos:bordero", args=[evento.pk])
    r.borderos = [(datas.exibir(s.inicio, fuso), f"{bordero}?sessao={s.pk}&formato=pdf") for s in plano.sessoes]
    return r


def csv_texto(r):
    fuso = r.evento.fuso_horario
    saida = io.StringIO()
    w = csv.writer(saida, delimiter=";")
    w.writerow(["Relatório de democratização de acesso", r.evento.nome])
    if r.inc:
        w.writerow(["Lei", r.inc.regra_copia["nome"], "Projeto", r.inc.numero_projeto, "Proponente", r.inc.proponente])
    w.writerow([])
    w.writerow(["Sessão", "Cota", "Regra", "Meta", "Emitidos", "Presentes", "Situação"])
    for parte in r.partes + ([r.total] if len(r.partes) > 1 else []):
        for x in parte.plano.cotas:
            w.writerow([parte.titulo, x.nome, x.regra_txt, x.meta, x.realizado, x.presentes, "Ok" if x.ok else "Fora da regra"])
    w.writerow([])
    w.writerow(["Sessão", "Público presente", "Vendidos", "Preço médio do inteiro", "Meia de estudante (%)"])
    for parte in r.partes + ([r.total] if len(r.partes) > 1 else []):
        p = parte.plano
        w.writerow([parte.titulo, parte.presentes, p.vendidos, f"{p.preco_medio:.2f}".replace(".", ",") if p.preco_medio else "",
                    str(p.meia_pct).replace(".", ",")])
    w.writerow([])
    w.writerow(["Meia-entrada por tipo", "Quantidade"])
    for nome, n in r.total.meias:
        w.writerow([nome, n])
    w.writerow([])
    w.writerow(["Entidade", "Tipo", "Sessão", "Cota", "Quantidade", "Emitidos", "Resgatados", "Presentes", "Situação"])
    for li in r.lotes:
        lote = li["lote"]
        w.writerow([lote.entidade.nome, lote.entidade.get_tipo_display(), datas.exibir(lote.sessao.inicio, fuso), lote.cota,
                    lote.quantidade, li["emitidos"], li["resgatados"], li["presentes"], lote.get_situacao_display()])
    w.writerow([])
    w.writerow(["Medida", "Tipo", "Sessão", "Foto"])
    for lista in r.medidas.values():
        for m in lista:
            w.writerow([m.descricao, m.get_tipo_display(), datas.exibir(m.sessao.inicio, fuso) if m.sessao_id else "Todas",
                        "Sim" if m.foto else "Não"])
    w.writerow([])
    w.writerow(["Ação formativa", "Data e hora", "Local", "Vagas", "Inscritos", "Presentes"])
    for li in r.acoes["linhas"]:
        a = li["acao"]
        w.writerow([a.titulo, datas.exibir(a.inicio, fuso), a.local, a.vagas, li["inscritos"], li["presentes"]])
    w.writerow(["Meta de ações formativas", r.acoes["meta"] if r.acoes["meta"] is not None else "", "Realizado", r.acoes["presentes"]])
    w.writerow([])
    w.writerow(["Itens fora da regra"])
    for parte in r.partes + ([r.total] if len(r.partes) > 1 else []):
        for motivo in parte.fora:
            w.writerow([parte.titulo, motivo])
    if r.prazo:
        w.writerow([])
        w.writerow(["Prazo da prestação de contas", datas.exibir(r.prazo, fuso)])
    return "\ufeff" + saida.getvalue()


def pdf(r, gerado_em):
    from fpdf import FPDF

    from pedidos.emissao import _latin1

    fuso = r.evento.fuso_horario
    doc = FPDF(format="A4", unit="mm")
    doc.set_title(_latin1(f"Relatório de democratização de acesso - {r.evento.nome}"))
    doc.set_author("Gestão de Shows")
    doc.add_page()

    def titulo(texto, tamanho=12):
        doc.ln(2)
        doc.set_font("Helvetica", "B", tamanho)
        doc.multi_cell(0, 7, _latin1(texto), new_x="LMARGIN", new_y="NEXT")
        doc.set_font("Helvetica", "", 9)

    def linha(*celulas, larguras=(60, 50, 20, 20, 20, 0), negrito=False):
        doc.set_font("Helvetica", "B" if negrito else "", 9)
        for n, (texto, largura) in enumerate(zip(celulas, larguras, strict=False)):
            ultimo = n == len(celulas) - 1
            doc.cell(largura if not ultimo else 0, 5, _latin1(str(texto))[:60], new_x="LMARGIN" if ultimo else "RIGHT",
                     new_y="NEXT" if ultimo else "TOP")

    titulo("Relatório de democratização de acesso", 15)
    doc.multi_cell(0, 5, _latin1(r.evento.nome), new_x="LMARGIN", new_y="NEXT")
    if r.inc:
        doc.multi_cell(0, 5, _latin1(f"{r.inc.regra_copia['nome']} · Projeto {r.inc.numero_projeto or '-'} · "
                                     f"Proponente {r.inc.proponente or '-'}"), new_x="LMARGIN", new_y="NEXT")
    for parte in r.partes + ([r.total] if len(r.partes) > 1 else []):
        p = parte.plano
        titulo(f"{'Sessão de ' if parte is not r.total else ''}{parte.titulo}", 11)
        linha("Cota", "Regra", "Meta", "Emitidos", "Presentes", "Situação", negrito=True)
        for x in p.cotas:
            linha(x.nome, x.regra_txt, x.meta, x.realizado, x.presentes, "Ok" if x.ok else "FORA DA REGRA")
        linha(f"Público presente: {parte.presentes}", f"Vendidos: {p.vendidos}",
              f"Preço médio do inteiro: {brl(p.preco_medio) if p.preco_medio is not None else '-'}",
              larguras=(45, 35, 0))
        linha(f"Meia de estudante: {str(p.meia_pct).replace('.', ',')}% dos vendidos", larguras=(0,))
        for motivo in parte.fora:
            doc.set_text_color(160, 30, 30)
            doc.multi_cell(0, 5, _latin1(f"Fora da regra: {motivo}"), new_x="LMARGIN", new_y="NEXT")
            doc.set_text_color(0, 0, 0)
    titulo("Meia-entrada por tipo", 11)
    for nome, n in r.total.meias or [("Nenhuma meia-entrada vendida", "")]:
        linha(nome, n, larguras=(120, 0))
    titulo("Cortesias para entidades", 11)
    linha("Entidade", "Sessão", "Cota", "Qtd.", "Presentes", "Situação", larguras=(60, 35, 30, 15, 20, 0), negrito=True)
    for li in r.lotes or []:
        lote = li["lote"]
        linha(lote.entidade.nome, datas.exibir(lote.sessao.inicio, fuso), lote.cota or "-", lote.quantidade, li["presentes"],
              lote.get_situacao_display(), larguras=(60, 35, 30, 15, 20, 0))
    if not r.lotes:
        linha("Nenhum lote emitido.", larguras=(0,))
    for tipo, rotulo in MedidaAcesso.Tipo.choices:
        titulo("Medidas de " + rotulo.lower() if tipo == "acessibilidade" else "Medidas de ampliação de acesso", 11)
        for m in r.medidas[tipo] or []:
            sessao = datas.exibir(m.sessao.inicio, fuso) if m.sessao_id else "todas as sessões"
            doc.multi_cell(0, 5, _latin1(f"- {m.descricao} ({sessao}){' · com foto' if m.foto else ''}"), new_x="LMARGIN", new_y="NEXT")
        if not r.medidas[tipo]:
            linha("Nenhuma registrada.", larguras=(0,))
    titulo("Ações formativas", 11)
    linha("Ação", "Data e hora", "Vagas", "Inscritos", "Presentes", larguras=(70, 35, 20, 20, 0), negrito=True)
    for li in r.acoes["linhas"]:
        a = li["acao"]
        linha(a.titulo, datas.exibir(a.inicio, fuso), a.vagas, li["inscritos"], li["presentes"], larguras=(70, 35, 20, 20, 0))
    meta = r.acoes["meta"]
    linha(f"Meta da regra: {meta if meta is not None else '-'} pessoas · Realizado: {r.acoes['presentes']}", larguras=(0,))
    titulo("Anexos", 11)
    doc.multi_cell(0, 5, _latin1("Borderôs das sessões e comprovantes dos lotes das entidades: baixe pelo painel "
                                 "(aba Incentivo › Relatório) e anexe junto com este relatório."), new_x="LMARGIN", new_y="NEXT")
    if r.prazo:
        titulo(f"Prazo da prestação de contas: {datas.exibir(r.prazo, fuso)}", 10)
    doc.ln(2)
    doc.set_font("Helvetica", "", 8)
    doc.multi_cell(0, 4, _latin1(f"Gerado em {datas.exibir(gerado_em, fuso)}. O sistema não envia nada ao Salic: "
                                 "o produtor faz o upload."), new_x="LMARGIN", new_y="NEXT")
    return bytes(doc.output())


# --- Medidas e prazos ---

def ler_avisos(texto):
    """'15, 5' → [15, 5]; None se inválido."""
    partes = [p.strip() for p in (texto or "").replace(";", ",").split(",") if p.strip()]
    if not partes or len(partes) > 5 or not all(p.isdecimal() and 1 <= int(p) <= 120 for p in partes):
        return None
    return sorted({int(p) for p in partes}, reverse=True)


def validar_foto(arquivo):
    if arquivo is None:
        return ""
    if arquivo.size > 5 * 1024 * 1024:
        return "A foto deve ter até 5 MB"
    if (arquivo.name.rsplit(".", 1)[-1].lower() if "." in arquivo.name else "") not in ("png", "jpg", "jpeg", "webp"):
        return "Envie a foto em PNG, JPG ou WebP"
    return ""


def _modelo():
    from comunicacao.models import ModeloEmail

    padrao = {**MODELO_PRAZO, "corpo_padrao": MODELO_PRAZO["corpo"], "sistema": True}
    modelo, _ = ModeloEmail.objects.get_or_create(codigo=ModeloEmail.Codigo.PRAZO_PRESTACAO, defaults=padrao)
    return modelo


def _preencher(texto, valores):
    for chave, valor in valores.items():
        texto = texto.replace("{" + chave + "}", str(valor))
    return texto


def avisar_prazos(agora=None):
    """Tarefa diária: avisa a produtora N dias antes do fim do prazo (padrão 15 e 5). Um e-mail por aviso."""
    from comunicacao.models import EnvioEmail
    from configuracoes.models import Produtora

    agora = agora or timezone.now()
    produtora = Produtora.objects.first()
    enviados = 0
    for inc in EventoIncentivado.objects.select_related("evento", "marcado_por"):
        fim = prazo(inc.evento, inc)
        if fim is None or fim <= agora:
            continue
        restantes = (fim - agora).days
        dias = [d for d in ler_avisos(inc.avisos_prazo) or [] if restantes < d]
        if not dias:
            continue
        aviso = min(dias)  # só o aviso mais próximo: quem marcou tarde não recebe os anteriores de uma vez
        destino = (produtora.email_contato if produtora and produtora.email_contato else inc.marcado_por.email)
        modelo = _modelo()
        valores = {"evento": inc.evento.nome, "lei": inc.regra_copia["nome"], "projeto": inc.numero_projeto or "-",
                   "prazo": datas.exibir(fim, inc.evento.fuso_horario), "dias": max(restantes, 0) + 1,
                   "link": f"{settings.SITE_URL}{reverse('incentivo:relatorio', args=[inc.evento.pk])}"}
        assunto = _preencher(modelo.assunto, valores)[:200]
        envio, criado = EnvioEmail.objects.get_or_create(
            chave_idempotencia=f"incentivo:prazo:{inc.pk}:{fim.date().isoformat()}:{aviso}",
            defaults={"modelo": modelo, "destinatario_email": destino, "evento": inc.evento, "assunto": assunto})
        if envio.situacao == EnvioEmail.Situacao.ENVIADO:
            continue
        envio.tentativas += 1
        try:
            EmailMessage(assunto, _preencher(modelo.corpo, valores), to=[destino]).send()
        except Exception as erro:  # noqa: BLE001 — fica registrado e a próxima rodada tenta de novo
            log.warning("email_falhou envio=%s erro=%s", envio.pk, type(erro).__name__)
            envio.situacao, envio.erro = EnvioEmail.Situacao.FALHOU, f"{type(erro).__name__}: {erro}"[:2000]
            envio.save(update_fields=["situacao", "erro", "tentativas"])
            continue
        envio.situacao, envio.erro, envio.enviado_em = EnvioEmail.Situacao.ENVIADO, "", timezone.now()
        envio.save(update_fields=["situacao", "erro", "enviado_em", "tentativas"])
        enviados += 1
    return enviados
