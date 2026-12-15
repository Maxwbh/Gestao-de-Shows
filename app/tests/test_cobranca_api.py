"""Cliente HTTP da Cobranca-API (COBRANCA_API=on) contra um gateway falso local."""
import json
import threading
from datetime import timedelta
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer

from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from configuracoes.models import ContaRecebimento
from pagamentos import cobranca_api
from pagamentos.servicos import FalhaTemporaria, RecusaDaApi


class Gateway(BaseHTTPRequestHandler):
    respostas = []  # (status, corpo) por chamada, em ordem
    chamadas = []

    def _responder(self):
        tamanho = int(self.headers.get("Content-Length") or 0)
        corpo = json.loads(self.rfile.read(tamanho) or b"null")
        Gateway.chamadas.append({"metodo": self.command, "caminho": self.path, "corpo": corpo,
                                 "cabecalhos": dict(self.headers)})
        status, resposta = Gateway.respostas.pop(0)
        bruto = json.dumps(resposta).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(bruto)))
        self.end_headers()
        self.wfile.write(bruto)

    do_POST = do_PATCH = _responder

    def log_message(self, *args):
        pass


class ComGateway(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.servidor = HTTPServer(("127.0.0.1", 0), Gateway)
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.servidor.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()
        super().tearDownClass()

    def setUp(self):
        Gateway.respostas, Gateway.chamadas = [], []
        self.api = cobranca_api.ApiCobranca(self.url, "expressar", "bapi_teste", "c6", "pix@expressar.test", timeout=2)


class CriarPix(ComGateway):
    TXID = "PEDIDO2027000000000000004242"

    def test_envia_txid_valor_e_prazo_e_devolve_copia_e_cola(self):
        Gateway.respostas = [(201, {"txid": self.TXID, "status": "pendente", "pix_copia_cola": "000201...6304ABCD"})]
        r = self.api.criar_pix(self.TXID, Decimal("80"), timezone.now() + timedelta(minutes=15))
        self.assertEqual(r, {"copia_e_cola": "000201...6304ABCD"})
        c = Gateway.chamadas[0]
        self.assertEqual((c["metodo"], c["caminho"]), ("POST", "/pix"))
        self.assertEqual(c["cabecalhos"]["Authorization"], "Bearer bapi_teste")
        self.assertEqual(c["cabecalhos"]["Idempotency-Key"], self.TXID)
        self.assertEqual(c["corpo"]["tenant_id"], "expressar")
        self.assertEqual((c["corpo"]["provider"], c["corpo"]["banco"]), ("on", "c6"))
        self.assertEqual(c["corpo"]["account_config"], {"chave_pix": "pix@expressar.test"})
        self.assertEqual((c["corpo"]["pix"]["txid"], c["corpo"]["pix"]["valor"]), (self.TXID, "80.00"))
        self.assertTrue(880 <= c["corpo"]["pix"]["expiracao_segundos"] <= 900)

    def test_4xx_e_recusa(self):
        Gateway.respostas = [(422, {"detail": "txid inválido"})]
        with self.assertRaisesRegex(RecusaDaApi, "422"):
            self.api.criar_pix(self.TXID, Decimal("80"), timezone.now() + timedelta(minutes=15))

    def test_5xx_429_e_sem_copia_e_cola_sao_falha_temporaria(self):
        for status, corpo in ((503, {"detail": "banco fora"}), (429, {}), (201, {"status": "pendente"})):
            Gateway.respostas = [(status, corpo)]
            with self.assertRaises(FalhaTemporaria):
                self.api.criar_pix(self.TXID, Decimal("80"), timezone.now() + timedelta(minutes=15))

    def test_gateway_fora_do_ar_e_falha_temporaria(self):
        api = cobranca_api.ApiCobranca("http://127.0.0.1:9", "expressar", "bapi_teste", "c6", "x", timeout=1)
        with self.assertRaises(FalhaTemporaria):
            api.criar_pix(self.TXID, Decimal("80"), timezone.now() + timedelta(minutes=15))


class Cancelar(ComGateway):
    def test_remove_o_pix_pelo_patch(self):
        Gateway.respostas = [(200, {"txid": "T", "status": "baixado"})]
        self.api.cancelar("T")
        c = Gateway.chamadas[0]
        self.assertEqual(c["metodo"], "PATCH")
        self.assertEqual(c["caminho"], "/pix/T?tenant_id=expressar&provider=on&banco=c6")
        self.assertEqual(c["corpo"], {"status": "REMOVIDA_PELO_USUARIO_RECEBEDOR"})

    def test_falha_vai_so_para_o_log(self):
        Gateway.respostas = [(500, {"detail": "erro"})]
        with self.assertLogs("pagamentos.cobranca_api", "WARNING"):
            self.api.cancelar("T")


class RegistrarCredenciais(ComGateway):
    def test_envia_credenciais_sem_token_e_devolve_token_e_certificado(self):
        Gateway.respostas = [(201, {"token": "bapi_novo", "certificado": {"titular": "EXPRESSAR", "valido_ate": "2027-12-01"}})]
        api = cobranca_api.ApiCobranca(self.url, "expressar", "", "c6", "", timeout=2)
        r = api.registrar_credenciais({"client_id": "id", "client_secret": "segredo"})
        self.assertEqual(r["token"], "bapi_novo")
        self.assertEqual(r["certificado"]["titular"], "EXPRESSAR")
        chamada = Gateway.chamadas[0]
        self.assertEqual((chamada["metodo"], chamada["caminho"]), ("POST", "/credenciais"))
        self.assertEqual(chamada["corpo"], {"tenant_id": "expressar", "provider": "on", "banco": "c6",
                                            "credentials": {"client_id": "id", "client_secret": "segredo"}})
        self.assertNotIn("Authorization", chamada["cabecalhos"])

    def test_sem_token_bapi_e_falha_temporaria(self):
        Gateway.respostas = [(200, {"token": "outro"})]
        with self.assertRaises(FalhaTemporaria):
            self.api.registrar_credenciais({})

    def test_credencial_recusada(self):
        Gateway.respostas = [(422, {"detail": "certificado inválido"})]
        with self.assertRaises(RecusaDaApi):
            self.api.registrar_credenciais({})


class Configuracao(TestCase):
    @override_settings(COBRANCA_API="on", COBRANCA_API_URL="https://gateway.test", COBRANCA_API_TOKEN="bapi_env",
                       COBRANCA_CHAVE_PIX="pix@env.test")
    def test_conta_de_recebimento_tem_prioridade_sobre_o_ambiente(self):
        api = cobranca_api.obter_api()
        self.assertEqual((api.token, api.chave_pix, api.banco), ("bapi_env", "pix@env.test", "c6"))
        ContaRecebimento.objects.create(id=1, banco="sicoob", chave_pix="pix@conta.test", token_cobranca_api="bapi_conta")
        api = cobranca_api.obter_api()
        self.assertEqual((api.token, api.chave_pix, api.banco), ("bapi_conta", "pix@conta.test", "sicoob"))

    @override_settings(COBRANCA_API="on", COBRANCA_API_URL="", COBRANCA_API_TOKEN="", COBRANCA_CHAVE_PIX="")
    def test_sem_configuracao_diz_o_que_falta(self):
        with self.assertRaisesRegex(RuntimeError, "COBRANCA_API_URL, token bapi_, chave Pix"):
            cobranca_api.obter_api()
