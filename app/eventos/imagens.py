"""Imagens do carrossel do evento (HU-145).

Até 10 por evento; JPG, PNG ou WebP; até 5 MB; mínimo 1200×600. A de ordem 0
é a capa: 1ª do carrossel e imagem da vitrine e do compartilhamento.
Cada arquivo aceito é reduzido (lado maior até 2400 px) e regravado em WebP.
"""
import io
import uuid

from django.core.files.base import ContentFile
from django.db import transaction
from PIL import Image, UnidentifiedImageError

from .models import ImagemEvento

MAXIMO = 10
MAX_BYTES = 5 * 1024 * 1024
MIN_LARGURA, MIN_ALTURA = 1200, 600
LADO_MAXIMO = 2400
FORMATOS = {"JPEG", "PNG", "WEBP"}


def _mb(n):
    return f"{n / 1024 / 1024:.1f}".replace(".", ",") + " MB"


def motivo_recusa(arquivo):
    """Motivo em texto para recusar o arquivo, ou None se ele serve."""
    if arquivo.size > MAX_BYTES:
        return f"{_mb(arquivo.size)}, acima de 5 MB"
    try:
        arquivo.seek(0)
        with Image.open(arquivo) as img:
            formato, (largura, altura) = img.format, img.size
            img.verify()
    except (UnidentifiedImageError, OSError, SyntaxError):
        return "Não é uma imagem JPG, PNG ou WebP"
    finally:
        arquivo.seek(0)
    if formato not in FORMATOS:
        return "Formato não aceito: use JPG, PNG ou WebP"
    if largura < MIN_LARGURA or altura < MIN_ALTURA:
        return f"{largura}×{altura} px, abaixo do mínimo de {MIN_LARGURA}×{MIN_ALTURA}"
    return None


def _comprimir(arquivo):
    arquivo.seek(0)
    with Image.open(arquivo) as img:
        img = img.convert("RGB")
        img.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
        saida = io.BytesIO()
        img.save(saida, "WEBP", quality=82, method=4)
    return ContentFile(saida.getvalue(), name=f"{uuid.uuid4().hex}.webp")


@transaction.atomic
def enviar(evento, arquivos):
    """Grava os arquivos aceitos no fim da lista. Devolve (enviadas, recusadas[(nome, motivo)])."""
    existentes = ImagemEvento.objects.select_for_update().filter(evento=evento).count()
    enviadas, recusadas = [], []
    for arquivo in arquivos:
        motivo = motivo_recusa(arquivo)
        if not motivo and existentes + len(enviadas) >= MAXIMO:
            motivo = f"O evento já tem {MAXIMO} imagens (máximo)"
        if motivo:
            recusadas.append((arquivo.name, motivo))
            continue
        enviadas.append(
            ImagemEvento.objects.create(evento=evento, arquivo=_comprimir(arquivo), ordem=existentes + len(enviadas))
        )
    return enviadas, recusadas


def _renumerar(lista):
    """Grava a ordem da lista (0 = capa). A restrição de ordem única é adiada até o commit."""
    for n, imagem in enumerate(lista):
        if imagem.ordem != n:
            imagem.ordem = n
            imagem.save(update_fields=["ordem", "atualizado_em"])


@transaction.atomic
def mover(imagem, passo):
    lista = list(ImagemEvento.objects.select_for_update().filter(evento_id=imagem.evento_id).order_by("ordem"))
    i = next(n for n, im in enumerate(lista) if im.pk == imagem.pk)
    j = i + passo
    if 0 <= j < len(lista):
        lista[i], lista[j] = lista[j], lista[i]
        _renumerar(lista)


@transaction.atomic
def definir_capa(imagem):
    lista = list(ImagemEvento.objects.select_for_update().filter(evento_id=imagem.evento_id).order_by("ordem"))
    lista.sort(key=lambda im: im.pk != imagem.pk)
    _renumerar(lista)


@transaction.atomic
def excluir(imagem):
    evento_id = imagem.evento_id
    imagem.arquivo.delete(save=False)
    imagem.delete()
    _renumerar(list(ImagemEvento.objects.select_for_update().filter(evento_id=evento_id).order_by("ordem")))


def salvar_textos(evento, textos):
    """``textos``: {id da imagem: texto alternativo}."""
    for imagem in ImagemEvento.objects.filter(evento=evento, pk__in=textos):
        texto = textos[imagem.pk].strip()[:200]
        if imagem.texto_alternativo != texto:
            imagem.texto_alternativo = texto
            imagem.save(update_fields=["texto_alternativo", "atualizado_em"])
