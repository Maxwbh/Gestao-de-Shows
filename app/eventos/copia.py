"""Duplicar evento (HU-014) e modelos de evento (HU-013).

``fotografar`` lê o que se repete de uma edição para outra; ``criar`` monta um
rascunho novo com isso. Copia: descrição, classificação, categoria, fuso,
visibilidade, limite por pedido, locais com a capacidade, imagens, ingressos
(preços, meia, limites, visibilidade), e-mails automáticos e a política própria.
Não copia: sessões e datas (ficam em branco), períodos de venda, vendas, pedidos,
participantes, cupons, cortesias, kits e portaria. O ingresso oculto ganha um
código de acesso novo, para o código da edição anterior não abrir a nova.
"""
import os
import uuid

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import transaction
from django.utils import timezone

from cadastros.models import TextoLegal, TipoEntrada, VersaoTextoLegal
from comunicacao.models import ComunicacaoAgendada, ModeloEmail
from ingressos.models import TipoIngresso, TipoIngressoEntrada
from ingressos.servicos import gerar_codigo_acesso

from . import servicos
from .models import Evento, EventoLocal, ImagemEvento

CAMPOS_EVENTO = ("descricao", "classificacao", "categoria_id", "fuso_horario", "visibilidade",
                 "limite_ingressos_por_pedido", "usa_politica_padrao")
CAMPOS_INGRESSO = ("nome", "descricao", "preco_inteira", "quantidade_por_sessao", "limite_por_pedido", "visivel",
                   "ordem", "tem_meia", "meia_regra", "meia_percentual", "meia_valor", "max_meias_por_sessao")
DECIMAIS = ("preco_inteira", "meia_percentual", "meia_valor")


def _copiar_arquivo(nome, pasta):
    """Cópia física do arquivo: apagar a imagem de um lado não apaga a do outro."""
    with default_storage.open(nome, "rb") as f:
        conteudo = f.read()
    return default_storage.save(f"{pasta}/{uuid.uuid4().hex}{os.path.splitext(nome)[1]}", ContentFile(conteudo))


def fotografar(evento, pasta_imagens=None):
    """Dados copiáveis do evento, em JSON. ``pasta_imagens``: copia as imagens já (modelo)."""
    dados = {"evento": {k: getattr(evento, k) for k in CAMPOS_EVENTO}}
    dados["locais"] = [{"local_id": el.local_id, "capacidade": el.capacidade} for el in evento.locais.all()]
    dados["imagens"] = [
        {"arquivo": _copiar_arquivo(im.arquivo.name, pasta_imagens) if pasta_imagens else im.arquivo.name,
         "ordem": im.ordem, "texto_alternativo": im.texto_alternativo}
        for im in ImagemEvento.objects.filter(evento=evento).order_by("ordem") if im.arquivo]
    dados["ingressos"] = []
    for t in TipoIngresso.objects.filter(evento=evento, ativo=True).order_by("ordem"):
        d = {k: getattr(t, k) for k in CAMPOS_INGRESSO}
        for k in DECIMAIS:
            d[k] = None if d[k] is None else str(d[k])
        d["entradas"] = list(TipoIngressoEntrada.objects.filter(tipo_ingresso=t).values_list("tipo_entrada_id", flat=True))
        dados["ingressos"].append(d)
    dados["comunicacoes"] = [{"modelo_id": c.modelo_id, "gatilho": c.gatilho, "deslocamento": c.deslocamento, "ativa": c.ativa}
                             for c in ComunicacaoAgendada.objects.filter(evento=evento)]
    politica = VersaoTextoLegal.objects.filter(
        evento=evento, tipo=TextoLegal.POLITICA_EVENTO, situacao=VersaoTextoLegal.Situacao.PUBLICADA).first()
    dados["politica"] = {"titulo": politica.titulo, "texto": politica.texto} if politica else None
    return dados


def resumo(dados):
    """Texto do que vai junto, para a tela de confirmação."""
    partes = []
    n = len(dados.get("ingressos", []))
    partes.append(f"{n} ingresso{'s' if n != 1 else ''}")
    n = len(dados.get("locais", []))
    partes.append(f"{n} local{'is' if n != 1 else ''} com a capacidade")
    n = len(dados.get("imagens", []))
    if n:
        partes.append(f"{n} {'imagem' if n == 1 else 'imagens'}")
    n = len(dados.get("comunicacoes", []))
    if n:
        partes.append(f"{n} e-mail{'s' if n != 1 else ''} automático{'s' if n != 1 else ''}")
    if dados.get("politica"):
        partes.append("política própria")
    return partes


@transaction.atomic
def criar(dados, nome, usuario, copiar_imagens=True):
    """Rascunho novo a partir dos dados; sessões e datas ficam em branco (etapa 2 do assistente)."""
    from cadastros.models import Local

    e = dados["evento"]
    evento = Evento.objects.create(
        nome=nome.strip(), slug=servicos._slug_livre(nome), criado_por=usuario, etapa_assistente=2,
        **{k: e[k] for k in CAMPOS_EVENTO if k in e},
    )
    if not evento.categoria_id:
        evento.categoria = servicos.categoria_padrao()
        evento.save(update_fields=["categoria"])
    from contas.permissoes import liberar_criador

    liberar_criador(usuario, evento)
    ativos = set(Local.objects.filter(pk__in=[li["local_id"] for li in dados["locais"]], ativo=True).values_list("pk", flat=True))
    for li in dados["locais"]:
        if li["local_id"] in ativos:
            EventoLocal.objects.create(evento=evento, local_id=li["local_id"], capacidade=li["capacidade"])
    for im in dados["imagens"]:
        if default_storage.exists(im["arquivo"]):
            arquivo = _copiar_arquivo(im["arquivo"], "eventos") if copiar_imagens else im["arquivo"]
            ImagemEvento.objects.create(evento=evento, arquivo=arquivo, ordem=im["ordem"], texto_alternativo=im["texto_alternativo"])
    for d in dados["ingressos"]:
        campos = {k: d[k] for k in CAMPOS_INGRESSO}
        if not campos["visivel"]:
            campos["codigo_acesso"] = gerar_codigo_acesso()
        tipo = TipoIngresso.objects.create(evento=evento, **campos)
        for entrada_id in TipoEntrada.objects.filter(pk__in=d["entradas"]).values_list("pk", flat=True):  # apagada no modelo: pula
            TipoIngressoEntrada.objects.create(tipo_ingresso=tipo, tipo_entrada_id=entrada_id)
    modelos = set(ModeloEmail.objects.filter(pk__in=[c["modelo_id"] for c in dados["comunicacoes"]]).values_list("pk", flat=True))
    for c in dados["comunicacoes"]:
        if c["modelo_id"] not in modelos:
            continue
        ComunicacaoAgendada.objects.create(evento=evento, **c)
    if dados.get("politica"):
        VersaoTextoLegal.objects.create(
            tipo=TextoLegal.POLITICA_EVENTO, evento=evento, versao=1, situacao=VersaoTextoLegal.Situacao.PUBLICADA,
            publicada_em=timezone.now(), publicada_por=usuario, **dados["politica"])
    return evento


def duplicar(evento, usuario, nome=None):
    return criar(fotografar(evento), nome or f"{evento.nome} (cópia)", usuario)
