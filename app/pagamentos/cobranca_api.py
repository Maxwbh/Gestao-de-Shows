"""Cliente da Cobranca-API do banco da conta de recebimento (HU-053, HU-121).

A aplicação fala com a API só por este contrato:

- ``criar_pix(txid, valor, expira_em)`` → ``{"copia_e_cola": "..."}``. Idempotente
  pelo txid (PUT /cob/{txid}). Levanta ``RecusaDaApi`` (4xx) ou
  ``FalhaTemporaria`` (timeout, 5xx).
- ``cancelar(txid)``: cancela o Pix ainda não pago.
- ``criar_link(referencia, valor, parcelas, expira_em, retorno, descricao)`` →
  ``{"id": "...", "url": "..."}``: link de pagamento do C6 para o cartão
  (HU-054), sempre com ``juros_por=loja`` e ``parcelas_fixas``. Idempotente pela
  referência (``Idempotency-Key``). O comprador digita o cartão no site do banco.
- ``cancelar_link(id_link)``: cancela o link ainda não pago.
- ``devolver_pix(txid, valor, devolucao_id)`` → ``{"status": "..."}``: devolução
  (total ou parcial) do Pix pago (HU-082). Status do BACEN: ``EM_PROCESSAMENTO``,
  ``DEVOLVIDO`` ou ``NAO_REALIZADO``. ``consultar_devolucao(txid, devolucao_id)``
  lê o mesmo status. Cartão não tem estorno na API: fica "Fazer no banco".

- Pix Automático (HU-184, Jornada 3 do BACEN): ``criar_location_recorrencia()`` →
  id do locrec; ``criar_recorrencia(...)`` → idRec; ``criar_pix`` da 1ª parcela com o
  mesmo txid da ativação; ``qr_recorrencia(id_rec, txid)`` → copia e cola do QR
  composto (paga a 1ª e autoriza as próximas); ``criar_cobranca_recorrente(txid,
  id_rec, valor, vencimento, info)`` agenda cada parcela (cobr) no banco;
  ``consultar_cobranca_recorrente(txid)`` e ``cancelar_recorrencia(id_rec)``.

``ApiSimulada`` atende desenvolvimento, testes e demonstração: gera um código
Pix no formato do BR Code, sem banco. O pagamento simulado entra pelo mesmo
``processar_aviso`` que trata o aviso assinado do banco.

``ApiCobranca`` fala com a Cobranca-API real (``COBRANCA_API=on``), caminho On:
``POST /pix`` com o txid (o gateway faz ``PUT /cob/{txid}`` no banco) e
``PATCH /pix/{txid}`` com o status de removida para cancelar. Sandbox ou
produção é só configuração: a URL do gateway, o tenant e o token ``bapi_`` da
credencial do banco cadastrada no gateway (``POST /credenciais``).
"""
import json
import logging
import secrets
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, timedelta
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.utils import timezone

from .servicos import FalhaTemporaria, RecusaDaApi

log = logging.getLogger(__name__)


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
        self.devolucoes = {}

    def criar_pix(self, txid, valor, expira_em):
        self.criados[txid] = valor
        return {"copia_e_cola": br_code(self.chave, valor, txid)}

    def cancelar(self, txid):
        self.cancelados.append(txid)

    def criar_link(self, referencia, valor, parcelas, expira_em, retorno, descricao=""):
        # Sem banco: o "link" leva direto à página de retorno, onde fica o "Simular pagamento".
        self.criados[referencia] = valor
        separador = "&" if "?" in retorno else "?"
        return {"id": f"SIM-{referencia}", "url": f"{retorno}{separador}simulado=1"}

    def cancelar_link(self, id_link):
        self.cancelados.append(id_link)

    def devolver_pix(self, txid, valor, devolucao_id):
        self.devolucoes[devolucao_id] = (txid, valor)
        return {"status": "DEVOLVIDO"}

    def consultar_devolucao(self, txid, devolucao_id):
        return {"status": "DEVOLVIDO" if devolucao_id in self.devolucoes else "NAO_REALIZADO"}

    # Pix Automático (HU-184)
    def criar_location_recorrencia(self):
        return str(len(self.criados) + 1)

    def criar_recorrencia(self, contrato, objeto, devedor_nome, devedor_cpf, data_inicial, data_final, valor, loc, txid):
        id_rec = f"RR00000000{data_inicial:%Y%m%d}{txid[:11]}"
        self.criados[id_rec] = valor
        return id_rec

    def qr_recorrencia(self, id_rec, txid):
        return br_code(self.chave, self.criados[txid], txid) if txid in self.criados else ""

    def criar_cobranca_recorrente(self, txid, id_rec, valor, vencimento, info=""):
        self.criados[txid] = valor
        return {"status": "CRIADA"}

    def consultar_cobranca_recorrente(self, txid):
        return {"status": "ATIVA"}

    def cancelar_recorrencia(self, id_rec):
        self.cancelados.append(id_rec)

    # Conciliação (HU-083): sem banco, o "banco" é o próprio sistema; nada diverge.
    def _como_no_sistema(self, **filtro):
        from .models import Cobranca

        c = Cobranca.objects.filter(**filtro).first()
        pago = bool(c and c.pago_em)
        return {"pago": pago, "status": "liquidado" if pago else "registrado", "valor": (c.valor_pago or c.valor_cobrado) if pago else None}

    def consultar_pix(self, txid):
        return self._como_no_sistema(id_externo=txid)

    def consultar_link(self, id_link):
        return {**self._como_no_sistema(id_link=id_link), "valor": None}

    def consultar_pix_automatico(self, txid):
        return self._como_no_sistema(id_externo=txid)

    def pix_recebidos(self, inicio, fim):
        from .models import Cobranca

        return [{"txid": c.id_externo, "e2eid": f"E{c.pk:031d}", "valor": c.valor_pago or c.valor_cobrado, "horario": c.pago_em}
                for c in Cobranca.objects.filter(meio="pix", pago_em__gte=inicio, pago_em__lt=fim)]


class ApiCobranca:
    """Cliente HTTP da Cobranca-API (gateway em https://github.com/Maxwbh/cobranca-api).

    Banco, chave Pix e token vêm da conta de recebimento (HU-007); enquanto a
    tela não existe, ``COBRANCA_API_TOKEN`` e ``COBRANCA_CHAVE_PIX`` suprem.
    4xx = ``RecusaDaApi`` (dados ou credencial); 408, 429, 5xx e rede =
    ``FalhaTemporaria`` (repetir com o mesmo txid é seguro).
    """

    REMOVIDA = "REMOVIDA_PELO_USUARIO_RECEBEDOR"

    def __init__(self, url, tenant_id, token, banco, chave_pix, timeout=10):
        self.url, self.tenant_id, self.token = url.rstrip("/"), tenant_id, token
        self.banco, self.chave_pix, self.timeout = banco, chave_pix, timeout

    @classmethod
    def da_configuracao(cls):
        from configuracoes.models import ContaRecebimento

        conta = ContaRecebimento.objects.filter(pk=1).first()
        token = (conta.token_cobranca_api if conta else "") or settings.COBRANCA_API_TOKEN
        chave = (conta.chave_pix if conta else "") or settings.COBRANCA_CHAVE_PIX
        faltam = [n for n, v in (("COBRANCA_API_URL", settings.COBRANCA_API_URL), ("token bapi_", token),
                                 ("chave Pix", chave)) if not v]
        if faltam:
            raise RuntimeError("Cobranca-API sem configuração: " + ", ".join(faltam))
        return cls(settings.COBRANCA_API_URL, settings.COBRANCA_TENANT_ID, token,
                   conta.banco if conta else "c6", chave, settings.COBRANCA_API_TIMEOUT)

    def _chamar(self, metodo, caminho, corpo=None, consulta=None, chave_idempotencia=None):
        url = self.url + caminho + ("?" + urllib.parse.urlencode(consulta) if consulta else "")
        cabecalhos = {"Accept": "application/json", "User-Agent": "gestao-de-shows"}
        if self.token:
            cabecalhos["Authorization"] = f"Bearer {self.token}"
        dados = None
        if corpo is not None:
            dados = json.dumps(corpo).encode()
            cabecalhos["Content-Type"] = "application/json"
        if chave_idempotencia:
            cabecalhos["Idempotency-Key"] = chave_idempotencia
        pedido = urllib.request.Request(url, data=dados, headers=cabecalhos, method=metodo)
        try:
            with urllib.request.urlopen(pedido, timeout=self.timeout) as resposta:  # noqa: S310 (URL da configuração)
                return json.loads(resposta.read().decode("utf-8") or "{}")
        except urllib.error.HTTPError as erro:
            detalhe = erro.read().decode("utf-8", "replace")[:300]
            if erro.code in (408, 429) or erro.code >= 500:
                raise FalhaTemporaria(f"Cobranca-API {erro.code}: {detalhe}") from erro
            raise RecusaDaApi(f"Cobranca-API {erro.code}: {detalhe}") from erro
        except (urllib.error.URLError, TimeoutError, ConnectionError) as erro:
            raise FalhaTemporaria(f"Cobranca-API fora do ar: {erro}") from erro
        except ValueError as erro:
            raise FalhaTemporaria("Cobranca-API respondeu algo que não é JSON") from erro

    def _consulta(self):
        return {"tenant_id": self.tenant_id, "provider": "on", "banco": self.banco}

    def criar_pix(self, txid, valor, expira_em):
        segundos = max(60, int((expira_em - timezone.now()).total_seconds()))
        corpo = {
            "tenant_id": self.tenant_id, "provider": "on", "banco": self.banco,
            "account_config": {"chave_pix": self.chave_pix},
            "pix": {"txid": txid, "valor": f"{valor:.2f}", "expiracao_segundos": segundos},
        }
        dados = self._chamar("POST", "/pix", corpo, chave_idempotencia=txid)
        copia_e_cola = dados.get("pix_copia_cola")
        if not copia_e_cola:
            raise FalhaTemporaria("Cobranca-API não devolveu o copia e cola")
        return {"copia_e_cola": copia_e_cola}

    def criar_link(self, referencia, valor, parcelas, expira_em, retorno, descricao=""):
        """``POST /checkout``: link do C6 com as parcelas escolhidas na tela de compra (HU-054).

        ``valor`` já traz o acréscimo calculado acima do "sem juros até"; por isso o
        link sai com ``juros_por=loja`` e ``parcelas_fixas``: o comprador não muda as
        parcelas no banco. Sem ``pagador``: o C6 exigiria o endereço completo.
        """
        corpo = {
            "tenant_id": self.tenant_id, "provider": "on", "banco": self.banco, "account_config": {},
            "checkout": {
                "valor": f"{valor:.2f}", "tipo": "credito", "parcelas": parcelas, "juros_por": "loja",
                "parcelas_fixas": True, "descricao": descricao[:140] or None, "expira_em": expira_em.isoformat(),
                "redirect_url": retorno, "external_reference_id": referencia,
            },
        }
        dados = self._chamar("POST", "/checkout", corpo, chave_idempotencia=referencia)
        if not dados.get("id") or not dados.get("url"):
            raise FalhaTemporaria("Cobranca-API não devolveu o link de pagamento")
        return {"id": str(dados["id"]), "url": dados["url"]}

    def cancelar_link(self, id_link):
        """``DELETE /checkout/{id}``. Roda depois do commit: falha só vai para o log."""
        try:
            self._chamar("DELETE", f"/checkout/{urllib.parse.quote(id_link)}", consulta=self._consulta())
        except (RecusaDaApi, FalhaTemporaria) as erro:
            log.warning("cancelar link %s falhou: %s", id_link, erro)

    def registrar_credenciais(self, credenciais):
        """``POST /credenciais``: as credenciais vão uma única vez; volta o token ``bapi_`` e o certificado."""
        corpo = {"tenant_id": self.tenant_id, "provider": "on", "banco": self.banco, "credentials": credenciais}
        dados = self._chamar("POST", "/credenciais", corpo)
        if not str(dados.get("token", "")).startswith("bapi_"):
            raise FalhaTemporaria("Cobranca-API não devolveu o token bapi_")
        return {"token": dados["token"], "certificado": dados.get("certificado") or {}}

    def _e2eid(self, txid):
        """``GET /pix/{txid}``: o ``raw`` traz o ``pix[0].endToEndId`` do BACEN depois do pagamento."""
        dados = self._chamar("GET", f"/pix/{urllib.parse.quote(txid)}", consulta=self._consulta())
        recebidos = (dados.get("raw") or {}).get("pix") or []
        e2eid = recebidos[0].get("endToEndId") if recebidos else None
        if not e2eid:
            raise RecusaDaApi(f"Pix {txid} sem endToEndId: o banco não mostra o pagamento")
        return e2eid

    def devolver_pix(self, txid, valor, devolucao_id):
        """``PUT /pix/recebidos/{e2eid}/devolucao/{id}`` (HU-082). Repetir com o mesmo id não devolve duas vezes."""
        e2eid = self._e2eid(txid)
        dados = self._chamar("PUT", f"/pix/recebidos/{urllib.parse.quote(e2eid)}/devolucao/{urllib.parse.quote(devolucao_id)}",
                             {"valor": f"{valor:.2f}"}, self._consulta(), chave_idempotencia=devolucao_id)
        return {"status": str(dados.get("status") or "EM_PROCESSAMENTO")}

    def consultar_devolucao(self, txid, devolucao_id):
        e2eid = self._e2eid(txid)
        dados = self._chamar("GET", f"/pix/recebidos/{urllib.parse.quote(e2eid)}/devolucao/{urllib.parse.quote(devolucao_id)}",
                             consulta=self._consulta())
        return {"status": str(dados.get("status") or "EM_PROCESSAMENTO")}

    # --- Pix Automático (HU-184): /pix-automatico ---

    def criar_location_recorrencia(self):
        """``POST /pix-automatico/locations``: o locrec que liga o QR à recorrência."""
        dados = self._chamar("POST", "/pix-automatico/locations", consulta=self._consulta())
        if not dados.get("id"):
            raise FalhaTemporaria("Cobranca-API não devolveu o locrec")
        return str(dados["id"])

    def criar_recorrencia(self, contrato, objeto, devedor_nome, devedor_cpf, data_inicial, data_final, valor, loc, txid):
        """``POST /pix-automatico/recorrencias`` mensal de valor fixo, com o locrec e o txid da ativação (Jornada 3)."""
        corpo = {
            "tenant_id": self.tenant_id, "provider": "on", "banco": self.banco,
            "account_config": {"chave_pix": self.chave_pix},
            "recorrencia": {
                "contrato": contrato, "objeto": objeto[:140], "devedor": {"nome": devedor_nome, "documento": devedor_cpf},
                "periodicidade": "MENSAL", "data_inicial": data_inicial.isoformat(), "data_final": data_final.isoformat(),
                "valor_fixo": f"{valor:.2f}", "politica_retentativa": "PERMITE_3R_7D",
                "loc": int(loc) if str(loc).isdecimal() else None, "txid_ativacao": txid,
            },
        }
        dados = self._chamar("POST", "/pix-automatico/recorrencias", corpo, chave_idempotencia=f"rec-{txid}")
        id_rec = dados.get("idRec") or dados.get("id_rec")
        if not id_rec:
            raise FalhaTemporaria("Cobranca-API não devolveu o idRec")
        return str(id_rec)

    def qr_recorrencia(self, id_rec, txid):
        """``GET /pix-automatico/recorrencias/{idRec}?txid=``: ``dadosQR.pixCopiaECola`` do QR composto."""
        dados = self._chamar("GET", f"/pix-automatico/recorrencias/{urllib.parse.quote(id_rec)}",
                             consulta=self._consulta() | {"txid": txid})
        return str(((dados.get("dadosQR") or {}).get("pixCopiaECola")) or "")

    def criar_cobranca_recorrente(self, txid, id_rec, valor, vencimento, info=""):
        """``PUT /pix-automatico/cobrancas/{txid}``: agenda a parcela (o BACEN quer pelo menos 2 dias antes)."""
        corpo = {"tenant_id": self.tenant_id, "provider": "on", "banco": self.banco,
                 "account_config": {"chave_pix": self.chave_pix},
                 "cobranca": {"id_rec": id_rec, "valor": f"{valor:.2f}", "data_vencimento": vencimento.isoformat(),
                              "info_adicional": info[:140] or None}}
        return self._chamar("PUT", f"/pix-automatico/cobrancas/{urllib.parse.quote(txid)}", corpo, chave_idempotencia=txid)

    def consultar_cobranca_recorrente(self, txid):
        return self._chamar("GET", f"/pix-automatico/cobrancas/{urllib.parse.quote(txid)}", consulta=self._consulta())

    def cancelar_recorrencia(self, id_rec):
        """``PATCH /pix-automatico/recorrencias/{idRec}`` status CANCELADA. Depois do commit: falha só vai para o log."""
        try:
            self._chamar("PATCH", f"/pix-automatico/recorrencias/{urllib.parse.quote(id_rec)}", {"status": "CANCELADA"},
                         self._consulta())
        except (RecusaDaApi, FalhaTemporaria) as erro:
            log.warning("cancelar recorrência %s falhou: %s", id_rec, erro)

    # --- Conciliação (HU-083) ---

    @staticmethod
    def _valor(texto):
        try:
            return Decimal(str(texto)) if texto not in (None, "") else None
        except (InvalidOperation, ValueError):
            return None

    def consultar_pix(self, txid):
        """``GET /pix/{txid}``: ``status`` normalizado (``liquidado`` = pago) e o valor pago em ``raw.pix[0].valor`` (BACEN)."""
        d = self._chamar("GET", f"/pix/{urllib.parse.quote(txid)}", consulta=self._consulta())
        recebidos = (d.get("raw") or {}).get("pix") or []
        valor = self._valor(recebidos[0].get("valor")) if recebidos else None
        return {"pago": d.get("status") == "liquidado", "status": d.get("status") or "", "valor": valor}

    def consultar_link(self, id_link):
        """``GET /checkout/{id}``: só o status. O valor do link não vem normalizado (pendência da Cobranca-API)."""
        d = self._chamar("GET", f"/checkout/{urllib.parse.quote(id_link)}", consulta=self._consulta())
        return {"pago": d.get("status") == "liquidado", "status": d.get("status") or "", "valor": None}

    def consultar_pix_automatico(self, txid):
        """``GET /pix-automatico/cobrancas/{txid}``: status do BACEN (``CONCLUIDA`` = paga)."""
        d = self.consultar_cobranca_recorrente(txid)
        bruto = d.get("raw") or d
        recebidos = bruto.get("pix") or []
        valor = self._valor(recebidos[0].get("valor")) if recebidos else None
        status = str(bruto.get("status") or d.get("status") or "")
        return {"pago": status.upper() in ("CONCLUIDA", "LIQUIDADO"), "status": status, "valor": valor}

    def pix_recebidos(self, inicio, fim):
        """``GET /pix/recebidos``: Pix que entraram na conta no período (lista ``pix`` do BACEN)."""
        rfc = "%Y-%m-%dT%H:%M:%SZ"
        consulta = {**self._consulta(), "inicio": inicio.astimezone(UTC).strftime(rfc), "fim": fim.astimezone(UTC).strftime(rfc)}
        d = self._chamar("GET", "/pix/recebidos", consulta=consulta)
        return [{"txid": p.get("txid") or "", "e2eid": p.get("endToEndId") or "", "valor": self._valor(p.get("valor")),
                 "horario": p.get("horario")} for p in d.get("pix") or []]

    def cancelar(self, txid):
        """Remove o Pix não pago. Roda depois do commit: falha só vai para o log
        (o Pix expira sozinho no prazo do calendário)."""
        try:
            self._chamar("PATCH", f"/pix/{urllib.parse.quote(txid)}", {"status": self.REMOVIDA}, self._consulta())
        except (RecusaDaApi, FalhaTemporaria) as erro:
            log.warning("cancelar Pix %s falhou: %s", txid, erro)


def registrar_credenciais(banco, credenciais):
    """Cadastra as credenciais do banco na Cobranca-API e devolve ``{"token", "certificado"}``.

    Nada das credenciais fica no Gestão de Shows: só o token e os metadados do certificado (HU-007).
    """
    if settings.COBRANCA_API == "simulada":
        hoje = timezone.localdate()
        return {"token": f"bapi_simulado_{secrets.token_hex(8)}", "certificado": {
            "situacao": "ok", "titular": f"SIMULADO-baas-api-sandbox.{banco}.test", "cnpj": "",
            "valido_ate": (hoje + timedelta(days=365)).isoformat(), "dias_restantes": 365}}
    if settings.COBRANCA_API == "on":
        if not settings.COBRANCA_API_URL:
            raise RuntimeError("Cobranca-API sem configuração: COBRANCA_API_URL")
        api = ApiCobranca(settings.COBRANCA_API_URL, settings.COBRANCA_TENANT_ID, "", banco, "",
                          settings.COBRANCA_API_TIMEOUT)
        return api.registrar_credenciais(credenciais)
    raise RuntimeError(f"Cobranca-API não configurada: {settings.COBRANCA_API}")


def obter_api_opcional():
    """Para expirar, desistir e atualizar: sem conta de recebimento configurada, devolve None em vez de falhar.

    Nesses caminhos a API só cancela no banco o Pix ou o link já criados; sem credencial nenhum foi criado
    por esta configuração, e a reserva ainda precisa vencer e devolver os lugares (tarefa de 1 em 1 min)."""
    try:
        return obter_api()
    except RuntimeError as e:
        log.warning("cobranca_api_indisponivel %s", e)
        return None


def obter_api():
    if settings.COBRANCA_API == "simulada":
        return ApiSimulada()
    if settings.COBRANCA_API == "on":
        return ApiCobranca.da_configuracao()
    raise RuntimeError(f"Cobranca-API não configurada: {settings.COBRANCA_API}")


def simulacao_ligada():
    """O botão "Simular pagamento" só existe com a API simulada em desenvolvimento."""
    return settings.COBRANCA_API == "simulada" and settings.DEBUG


def chave_simulada():
    return f"simulado-{timezone.now():%Y%m%d%H%M%S}-{secrets.token_hex(4)}"
