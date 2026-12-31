"""Formato único de data e hora do sistema: dd/mm/aaaa hh:mm (24 h).

Os campos de data são de texto com máscara (``static/datas.js``), e não os campos nativos
do navegador, que seguem o idioma do aparelho (mm/dd e AM/PM). A leitura aceita o formato
brasileiro e, por compatibilidade, o ISO (aaaa-mm-dd e aaaa-mm-ddThh:mm).
"""

from datetime import date, datetime, time
from zoneinfo import ZoneInfo

DATA = "%d/%m/%Y"
HORA = "%H:%M"
DATA_HORA = f"{DATA} {HORA}"


def _fuso(fuso):
    return ZoneInfo(fuso) if isinstance(fuso, str) else fuso


def exibir(dt, fuso=None):
    """``dd/mm/aaaa hh:mm`` no fuso dado (ou no do próprio valor)."""
    if not dt:
        return ""
    return (dt.astimezone(_fuso(fuso)) if fuso else dt).strftime(DATA_HORA)


def exibir_data(d, fuso=None):
    if not d:
        return ""
    if isinstance(d, datetime) and fuso:
        d = d.astimezone(_fuso(fuso))
    return d.strftime(DATA)


def ler_data_hora(texto, fuso):
    """Data e hora informadas no fuso do evento; None se vazio ou inválido."""
    texto = " ".join((texto or "").replace("T", " ").split())
    if not texto:
        return None
    for formato in (DATA_HORA, f"{DATA} %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(texto, formato).replace(tzinfo=_fuso(fuso))
        except ValueError:
            continue
    return None


def ler_data(texto):
    texto = (texto or "").strip()
    for formato in (DATA, "%Y-%m-%d"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            continue
    return None


def ler_hora(texto):
    texto = (texto or "").strip()
    for formato in (HORA, "%H:%M:%S"):
        try:
            return datetime.strptime(texto, formato).time()
        except ValueError:
            continue
    return None


__all__ = ["DATA", "DATA_HORA", "HORA", "date", "exibir", "exibir_data", "ler_data", "ler_data_hora", "ler_hora", "time"]
