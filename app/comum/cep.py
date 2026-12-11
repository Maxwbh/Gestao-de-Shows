"""Busca do endereço pelo CEP (HU-020): BrasilAPI, com ViaCEP de reserva.

A BrasilAPI (``/api/cep/v2``) já consulta vários provedores e devolve, além do
endereço, o fuso (``timezoneName``) e as coordenadas, que servem ao mapa da
página do evento. Se ela estiver fora do ar ou demorar, tenta o ViaCEP, que não
traz fuso nem coordenadas. CEP inexistente não vai para a reserva.

A busca só preenche o formulário: o produtor confere e pode digitar à mão; o
cadastro nunca depende do serviço estar no ar. Resultado encontrado fica em
cache por 30 dias. O log leva só o CEP e o motivo (CEP não é dado pessoal aqui:
é o endereço do local).
"""
import json
import logging
import re
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass

from django.conf import settings
from django.core.cache import cache

log = logging.getLogger(__name__)

# Fusos IANA do Brasil → os quatro do cadastro (sem horário de verão desde 2019).
FUSO_EQUIVALENTE = {
    "America/Noronha": "America/Noronha",
    **dict.fromkeys(["America/Sao_Paulo", "America/Belem", "America/Fortaleza", "America/Recife",
                     "America/Araguaina", "America/Maceio", "America/Bahia", "America/Santarem"],
                    "America/Sao_Paulo"),
    **dict.fromkeys(["America/Manaus", "America/Campo_Grande", "America/Cuiaba", "America/Porto_Velho",
                     "America/Boa_Vista"], "America/Manaus"),
    **dict.fromkeys(["America/Rio_Branco", "America/Eirunepe"], "America/Rio_Branco"),
}


@dataclass
class Endereco:
    cep: str
    logradouro: str
    bairro: str
    cidade: str
    uf: str
    fuso_horario: str = ""
    latitude: str = ""
    longitude: str = ""
    fonte: str = ""


class CepNaoEncontrado(Exception):
    pass


class CepIndisponivel(Exception):
    pass


def digitos(cep):
    d = re.sub(r"\D", "", cep or "")
    return d if len(d) == 8 else None


def _get(url):
    pedido = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "gestao-de-shows"})
    with urllib.request.urlopen(pedido, timeout=settings.CEP_TIMEOUT) as resposta:  # noqa: S310 (URL fixa)
        return json.loads(resposta.read().decode("utf-8"))


def _brasilapi(cep):
    dados = _get(f"{settings.BRASILAPI_URL}/api/cep/v2/{cep}")
    coord = (dados.get("location") or {}).get("coordinates") or {}
    return Endereco(
        cep=cep, logradouro=dados.get("street") or "", bairro=dados.get("neighborhood") or "",
        cidade=dados.get("city") or "", uf=(dados.get("state") or "").upper(),
        fuso_horario=FUSO_EQUIVALENTE.get(dados.get("timezoneName") or "", ""),
        latitude=str(coord.get("latitude") or ""), longitude=str(coord.get("longitude") or ""), fonte="BrasilAPI",
    )


def _viacep(cep):
    dados = _get(f"{settings.VIACEP_URL}/ws/{cep}/json/")
    if dados.get("erro"):
        raise CepNaoEncontrado(cep)
    return Endereco(cep=cep, logradouro=dados.get("logradouro") or "", bairro=dados.get("bairro") or "",
                    cidade=dados.get("localidade") or "", uf=(dados.get("uf") or "").upper(), fonte="ViaCEP")


def buscar(cep):
    """Endereço do CEP. Levanta CepNaoEncontrado ou CepIndisponivel."""
    cep = digitos(cep)
    if not cep:
        raise CepNaoEncontrado(cep)
    chave = f"cep:{cep}"
    if guardado := cache.get(chave):
        return Endereco(**guardado)
    for nome, provedor in (("brasilapi", _brasilapi), ("viacep", _viacep)):
        try:
            endereco = provedor(cep)
        except urllib.error.HTTPError as erro:
            if erro.code in (400, 404):
                raise CepNaoEncontrado(cep) from erro
            log.warning("cep_falhou cep=%s provedor=%s http=%s", cep, nome, erro.code)
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as erro:
            log.warning("cep_falhou cep=%s provedor=%s erro=%s", cep, nome, type(erro).__name__)
        else:
            cache.set(chave, asdict(endereco), 30 * 24 * 60 * 60)
            return endereco
    raise CepIndisponivel(cep)
