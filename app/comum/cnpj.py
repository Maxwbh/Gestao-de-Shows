"""CNPJ: dígitos verificadores e busca dos dados na BrasilAPI (HU-003).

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


def digitos(cnpj):
    return re.sub(r"\D", "", cnpj or "")


def valido(cnpj):
    """Os dois dígitos verificadores do CNPJ numérico (14 dígitos)."""
    d = digitos(cnpj)
    if len(d) != 14 or d == d[0] * 14:
        return False
    for tamanho in (12, 13):
        pesos = list(range(tamanho - 7, 1, -1)) + list(range(9, 1, -1))
        soma = sum(int(n) * p for n, p in zip(d[:tamanho], pesos, strict=True))
        resto = soma % 11
        if int(d[tamanho]) != (0 if resto < 2 else 11 - resto):
            return False
    return True


def formatar(cnpj):
    d = digitos(cnpj)
    return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}" if len(d) == 14 else cnpj


def _telefone(ddd_numero):
    d = digitos(ddd_numero)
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
    cnpj = digitos(cnpj)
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
