"""Cliente da Cobranca-API do banco da conta de recebimento (HU-053, HU-121).

A aplicação fala com a API só por este contrato:

- ``criar_pix(txid, valor, expira_em)`` → ``{"copia_e_cola": "..."}``. Idempotente
  pelo txid (PUT /cob/{txid}). Levanta ``RecusaDaApi`` (4xx) ou
  ``FalhaTemporaria`` (timeout, 5xx).
- ``cancelar(txid)``: cancela o Pix ainda não pago.

``ApiSimulada`` atende desenvolvimento, testes e demonstração: gera um código
Pix no formato do BR Code, sem banco. O pagamento simulado entra pelo mesmo
``processar_aviso`` que trata o aviso assinado do banco. O cliente do C6 entra
quando houver as credenciais do sandbox.
"""
import secrets

from django.conf import settings
from django.utils import timezone


def _campo(id_, valor):
    return f"{id_}{len(valor):02d}{valor}"


def _crc16(texto):
    # CRC16-CCITT (0x1021, inicial 0xFFFF), usado no BR Code.
    crc = 0xFFFF
    for byte in texto.encode():
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if crc & 0x8000 else crc << 1
            crc &= 0xFFFF
    return f"{crc:04X}"


def br_code(chave, valor, txid, nome="EXPRESSAR", cidade="SETE LAGOAS"):
    """Código Pix copia e cola (BR Code) com o txid. Usado pela simulação."""
    conta = _campo("00", "br.gov.bcb.pix") + _campo("01", chave)
    corpo = (
        _campo("00", "01") + _campo("26", conta) + _campo("52", "0000") + _campo("53", "986")
        + _campo("54", f"{valor:.2f}") + _campo("58", "BR") + _campo("59", nome[:25]) + _campo("60", cidade[:15])
        + _campo("62", _campo("05", txid[:25])) + "6304"
    )
    return corpo + _crc16(corpo)


class ApiSimulada:
    """Cobranca-API falsa: cria o Pix na hora e guarda o que foi pedido."""

    chave = "pix@expressar.test"

    def __init__(self):
        self.criados = {}
        self.cancelados = []

    def criar_pix(self, txid, valor, expira_em):
        self.criados[txid] = valor
        return {"copia_e_cola": br_code(self.chave, valor, txid)}

    def cancelar(self, txid):
        self.cancelados.append(txid)


def obter_api():
    if settings.COBRANCA_API == "simulada":
        return ApiSimulada()
    raise RuntimeError(f"Cobranca-API não configurada: {settings.COBRANCA_API}")


def simulacao_ligada():
    """O botão "Simular pagamento" só existe com a API simulada em desenvolvimento."""
    return settings.COBRANCA_API == "simulada" and settings.DEBUG


def chave_simulada():
    return f"simulado-{timezone.now():%Y%m%d%H%M%S}-{secrets.token_hex(4)}"
