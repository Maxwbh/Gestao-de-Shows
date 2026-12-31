"""CSV para abrir no Excel/LibreOffice sem virar fórmula (injeção de fórmula em CSV)."""
import csv
import re

PERIGOSOS = ("=", "+", "-", "@", "\t", "\r")
NUMERO = re.compile(r"^[-+]?\d[\d.]*(,\d+)?%?$")


def celula(valor):
    """Texto que começa com = + - @ ganha um apóstrofo; número negativo (-10,00) fica como está."""
    if isinstance(valor, str) and valor.startswith(PERIGOSOS) and not NUMERO.match(valor):
        return "'" + valor
    return valor


class _Escritor:
    def __init__(self, saida, **kw):
        self._w = csv.writer(saida, **kw)

    def writerow(self, linha):
        return self._w.writerow([celula(v) for v in linha])

    def writerows(self, linhas):
        for linha in linhas:
            self.writerow(linha)


def escritor(saida, delimiter=";"):
    return _Escritor(saida, delimiter=delimiter)
