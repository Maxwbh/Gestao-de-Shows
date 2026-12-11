"""CNPJ: dígitos verificadores e busca dos dados na BrasilAPI (HU-003).

Aceita o CNPJ numérico e o alfanumérico (IN RFB 2.229/2024, emitido para
inscrições novas desde julho de 2026): 12 posições com letras A–Z ou números e
2 dígitos verificadores numéricos. O cálculo é o mesmo módulo 11, com cada
caractere valendo o código ASCII menos 48 (0–9 = 0–9, A = 17 … Z = 42).
Guardado plano e em maiúsculas, sem pontuação.

``GET /api/cnpj/v1/{cnpj}`` devolve os dados públicos da Receita Federal. Usamos
só os campos da tela da produtora; o quadro de sócios (``qsa``) e o resto da
resposta não são guardados nem vão para o log (LGPD). O endereço vem em
maiúsculas e sem acento; se o CEP da Receita existir, a busca do CEP traz o
endereço com a grafia certa.

Como no CEP, a consulta só preenche o formulário: sem o serviço, o
administrador digita os dados. Resultado em cache por 1 dia.
"""
import logging
import re
import urllib.error
from dataclasses import asdict, dataclass

from django.conf import settings
from django.core.cache import cache

from comum import cep as busca_cep
from comum.brasilapi import get_json as _get

log = logging.getLogger(__name__)


@dataclass
class DadosCnpj:
    cnpj: str
    razao_social: str
    nome_fantasia: str
    situacao: str
    cep: str
    logradouro: str
    numero: str
    complemento: str
    bairro: str
    cidade: str
    uf: str
    telefone: str
    email: str
    fuso_horario: str = ""


class CnpjNaoEncontrado(Exception):
    pass


class CnpjIndisponivel(Exception):
    pass


FORMATO = re.compile(r"[A-Z0-9]{12}[0-9]{2}")


def normalizar(cnpj):
    """'12.abc.345/01de-35' → '12ABC34501DE35': sem pontuação e em maiúsculas."""
    return re.sub(r"[^A-Z0-9]", "", (cnpj or "").upper())


def _dv(base):
    pesos = list(range(len(base) - 7, 1, -1)) + list(range(9, 1, -1))
    resto = sum((ord(c) - 48) * p for c, p in zip(base, pesos, strict=True)) % 11
    return "0" if resto < 2 else str(11 - resto)


def valido(cnpj):
    """Os dois dígitos verificadores, para o CNPJ numérico e o alfanumérico."""
    c = normalizar(cnpj)
    if not FORMATO.fullmatch(c) or c == c[0] * 14:
        return False
    return _dv(c[:12]) == c[12] and _dv(c[:13]) == c[13]


def formatar(cnpj):
    c = normalizar(cnpj)
    return f"{c[:2]}.{c[2:5]}.{c[5:8]}/{c[8:12]}-{c[12:]}" if len(c) == 14 else cnpj


def _telefone(ddd_numero):
    d = re.sub(r"\D", "", ddd_numero or "")
    if len(d) == 10:
        return f"({d[:2]}) {d[2:6]}-{d[6:]}"
    if len(d) == 11:
        return f"({d[:2]}) {d[2:7]}-{d[7:]}"
    return ""


def _titulo(texto):
    """'SETE LAGOAS' → 'Sete Lagoas', mantendo 'de', 'da', 'do' minúsculos."""
    pequenas = {"de", "da", "do", "das", "dos", "e"}
    palavras = (texto or "").strip().lower().split()
    return " ".join(p if i and p in pequenas else p.capitalize() for i, p in enumerate(palavras))


def buscar(cnpj):
    """Dados do CNPJ. Levanta CnpjNaoEncontrado ou CnpjIndisponivel."""
    cnpj = normalizar(cnpj)
    if not valido(cnpj):
        raise CnpjNaoEncontrado(cnpj)
    chave = f"cnpj:{cnpj}"
    if guardado := cache.get(chave):
        return DadosCnpj(**guardado)
    try:
        r = _get(f"{settings.BRASILAPI_URL}/api/cnpj/v1/{cnpj}")
    except urllib.error.HTTPError as erro:
        if erro.code in (400, 404):
            raise CnpjNaoEncontrado(cnpj) from erro
        log.warning("cnpj_falhou http=%s", erro.code)
        raise CnpjIndisponivel(cnpj) from erro
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as erro:
        log.warning("cnpj_falhou erro=%s", type(erro).__name__)
        raise CnpjIndisponivel(cnpj) from erro
    tipo = (r.get("descricao_tipo_de_logradouro") or "").strip()
    logradouro = (r.get("logradouro") or "").strip()
    if tipo and not logradouro.upper().startswith(tipo.upper()):
        logradouro = f"{tipo} {logradouro}"
    dados = DadosCnpj(
        cnpj=cnpj, razao_social=(r.get("razao_social") or "").strip(),
        nome_fantasia=(r.get("nome_fantasia") or "").strip(),
        situacao=(r.get("descricao_situacao_cadastral") or "").strip().upper(),
        cep=busca_cep.digitos(str(r.get("cep") or "")) or "",
        logradouro=_titulo(logradouro), numero=(r.get("numero") or "").strip(),
        complemento=_titulo(r.get("complemento") or ""), bairro=_titulo(r.get("bairro")),
        cidade=_titulo(r.get("municipio")), uf=(r.get("uf") or "").upper(),
        telefone=_telefone(r.get("ddd_telefone_1") or ""), email=(r.get("email") or "").strip().lower(),
    )
    # A busca do CEP corrige a grafia (acentos) e traz o fuso; se falhar, fica o da Receita.
    if dados.cep:
        try:
            e = busca_cep.buscar(dados.cep)
        except (busca_cep.CepNaoEncontrado, busca_cep.CepIndisponivel):
            pass
        else:
            dados.logradouro = e.logradouro or dados.logradouro
            dados.bairro = e.bairro or dados.bairro
            dados.cidade = e.cidade or dados.cidade
            dados.uf = e.uf or dados.uf
            dados.fuso_horario = e.fuso_horario
    cache.set(chave, asdict(dados), 24 * 60 * 60)
    return dados
