"""Cartão de crédito pelo link do C6 (HU-054): parcelas com o acréscimo à vista (CDC), link com
parcelas fixas, retorno ao site, confirmação pelo aviso checkout.* e cancelamento do link ao expirar."""
import hashlib
import hmac
import json
from datetime import timedelta
from decimal import Decimal
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from configuracoes.models import ContaRecebimento
from pagamentos import cobranca_api
from pagamentos import servicos as pagamentos
from pagamentos.models import AvisoPagamento, Cobranca
from pedidos import compra
from pedidos.models import Pedido
from tests.test_compra import Comprador
from tests.test_kits_compra import ComKitAVenda


class ApiQueGuarda(cobranca_api.ApiSimulada):
    """Uma instância só para o teste inteiro: guarda os links criados e os cancelados."""

    def __init__(self, falhar=False):
        super().__init__()
        self.falhar, self.links = falhar, []

    def criar_link(self, referencia, valor, parcelas, expira_em, retorno, descricao=""):
        if self.falhar:
            raise pagamentos.FalhaTemporaria("timeout")
        self.links.append((referencia, valor, parcelas, descricao))
        return super().criar_link(referencia, valor, parcelas, expira_em, retorno, descricao)


class OpcoesDeParcelas(TestCase):
    def conta(self, **campos):
        return ContaRecebimento(situacao="conectada", ingressos_cartao=True, **campos)

    def test_sem_juros_ate_6x_e_acrescimo_do_contrato_depois(self):
        opcoes = compra.opcoes_parcelas(Decimal("80.00"), self.conta())
        self.assertEqual([o["n"] for o in opcoes], list(range(1, 13)))
        self.assertEqual(opcoes[0]["texto"], "1× de R$ 80,00 (à vista)")
        self.assertEqual(opcoes[5]["texto"], "6× de R$ 13,33 sem juros")
        self.assertEqual(opcoes[6]["texto"], "7× de R$ 13,02 · total R$ 91,12 (acréscimo de 13,90%)")
        self.assertEqual((opcoes[6]["total"], opcoes[6]["acrescimo"]), (Decimal("91.12"), Decimal("11.12")))

    def test_sem_juros_ate_zero_e_maximo_menor(self):
        opcoes = compra.opcoes_parcelas(Decimal("80.00"), self.conta(cartao_parcelas_max=3, cartao_sem_juros_ate=0))
        self.assertEqual(len(opcoes), 3)
        self.assertFalse(any(o["sem_juros"] for o in opcoes))
        self.assertIn("acréscimo de", opcoes[0]["texto"])


class CartaoNoPagamento(Comprador):
    def setUp(self):
        super().setUp()
        ContaRecebimento.objects.update(ingressos_cartao=True)
        self.api = ApiQueGuarda()

    def pagar(self, pedido, **dados):
        with mock.patch("pedidos.views.obter_api_opcional", lambda: self.api):
            return self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pagar"} | dados)

    def test_so_aparece_com_o_cartao_ativo_para_ingressos(self):
        pedido = self.ate_pagamento(1, 0)
        url = reverse("pedidos:pagamento", args=[pedido.numero])
        tela = self.client.get(url)
        self.assertContains(tela, "Cartão de crédito")
        self.assertContains(tela, "Parcelas · 1x a 6x sem juros; 7x a 12x com acréscimo")
        self.assertContains(tela, "7× de R$ 13,02 · total R$ 91,12 (acréscimo de 13,90%)")
        # Parcelas em lista suspensa (padrão MS-UX: lista longa): opção curta, texto completo no data-texto.
        self.assertContains(tela, '<select id="id-parcelas" name="parcelas">')
        self.assertContains(tela, '>7× de R$ 13,02</option>')
        self.assertContains(tela, '>2× de R$ 40,00 sem juros</option>')
        self.assertContains(tela, ' à vista</option>')
        self.assertContains(tela, "Você paga num link do C6")
        self.assertContains(tela, ">Continuar<")
        ContaRecebimento.objects.update(ingressos_cartao=False, kits_cartao=True)
        tela = self.client.get(url)
        self.assertNotContains(tela, "Cartão de crédito")
        self.assertContains(tela, "Gerar Pix")

    def test_link_com_as_parcelas_escolhidas_e_volta_ao_site(self):
        pedido = self.ate_pagamento(1, 0)
        r = self.pagar(pedido, meio="cartao", parcelas="7")
        cobranca = Cobranca.objects.get(pedido=pedido)
        self.assertEqual((cobranca.meio, cobranca.parcelas, cobranca.situacao), ("cartao", 7, "criada"))
        self.assertEqual((cobranca.valor, cobranca.acrescimo, cobranca.valor_cobrado),
                         (Decimal("80.00"), Decimal("11.12"), Decimal("91.12")))
        self.assertEqual(self.api.links, [(cobranca.id_externo, Decimal("91.12"), 7, f"Pedido {pedido.numero} · ingressos")])
        self.assertEqual(cobranca.id_link, f"SIM-{cobranca.id_externo}")
        # Simulado: o "banco" devolve direto à página de retorno.
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r["Location"], f"http://testserver/pedido/{pedido.numero}/pagamento/?retorno=1&simulado=1")
        pedido.refresh_from_db()
        self.assertEqual((pedido.situacao, pedido.meio_pagamento), ("aguardando", "cartao"))
        tela = self.client.get(r["Location"])
        self.assertContains(tela, "Aguardando pagamento<span class=\"oculto\"> no cartão</span>")
        self.assertContains(tela, "Você voltou do banco.")
        self.assertContains(tela, "7× no cartão de crédito · acréscimo de R$ 11,12 sobre R$ 80,00")
        situacao = self.client.get(reverse("pedidos:situacao", args=[pedido.numero]))
        self.assertContains(situacao, "Aguardando pagamento<span class=\"oculto\"> no cartão</span>")
        self.assertContains(self.client.get(reverse("pedidos:meus_ingressos")), "Pague no cartão até")

    def test_parcelas_fora_do_maximo_nao_gera_link(self):
        ContaRecebimento.objects.update(cartao_parcelas_max=6, cartao_sem_juros_ate=6)
        pedido = self.ate_pagamento(1, 0)
        r = self.pagar(pedido, meio="cartao", parcelas="7")
        self.assertRedirects(r, reverse("pedidos:pagamento", args=[pedido.numero]))
        self.assertFalse(Cobranca.objects.exists())

    def test_timeout_no_cartao_e_depois_pix_descarta_a_tentativa(self):
        pedido = self.ate_pagamento(1, 0)
        self.api.falhar = True
        tela = self.pagar(pedido, meio="cartao", parcelas="3")
        self.assertContains(tela, "Gerando o link do cartão…")
        self.assertContains(tela, "Tentar de novo")
        self.api.falhar = False
        with self.captureOnCommitCallbacks(execute=True):
            self.pagar(pedido, meio="pix")
        self.assertEqual(list(Cobranca.objects.filter(pedido=pedido).order_by("pk").values_list("meio", "situacao")),
                         [("cartao", "cancelada"), ("pix", "criada")])

    @override_settings(COBRANCA_AVISO_SEGREDO="segredo-de-teste")
    def test_aviso_checkout_confirma_pelo_id_do_link(self):
        pedido = self.ate_pagamento(1, 0)
        self.pagar(pedido, meio="cartao", parcelas="7")
        cobranca = Cobranca.objects.get(pedido=pedido)

        def enviar(valor):
            corpo = {"event": "checkout.atualizado", "id": cobranca.id_link, "status": "liquidado", "valor": valor,
                     "confirmado": True}
            bruto = json.dumps(corpo).encode()
            assinatura = "sha256=" + hmac.new(b"segredo-de-teste", bruto, hashlib.sha256).hexdigest()
            return self.client.post(reverse("aviso_pix"), bruto, content_type="application/json", HTTP_X_SIGNATURE=assinatura)

        # O link cobra o pedido com o acréscimo: é esse o valor que confirma.
        self.assertEqual(enviar("91.12").json(), {"resultado": "processado"})
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.CONFIRMADO)
        self.assertEqual(AvisoPagamento.objects.get(resultado="processado").tipo, "cartao")

    def test_link_cancelado_quando_o_prazo_vence(self):
        pedido = self.ate_pagamento(1, 0)
        self.pagar(pedido, meio="cartao", parcelas="2")
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            self.assertTrue(pagamentos.expirar_pedido(pedido.pk, timezone.now() + timedelta(hours=1), self.api))
        self.assertEqual(self.api.cancelados, [cobranca.id_link])
        cobranca.refresh_from_db()
        self.assertEqual(cobranca.situacao, "expirada")


class CartaoNoKit(ComKitAVenda):
    def test_kit_pago_no_cartao(self):
        ContaRecebimento.objects.update(kits_cartao=True)
        pedido = self.reservar(1)
        url = reverse("pedidos:kit_pedido", args=[pedido.numero])
        tela = self.client.get(url)
        self.assertContains(tela, "Cartão de crédito")
        self.assertContains(tela, "Cancelar compra")
        api = ApiQueGuarda()
        with mock.patch("kits.views_compra.obter_api_opcional", lambda: api):
            r = self.client.post(url, {"acao": "pagar", "meio": "cartao", "parcelas": "1"})
        self.assertTrue(r["Location"].startswith(f"http://testserver{url}?retorno=1"))
        cobranca = Cobranca.objects.get(pedido=pedido)
        self.assertEqual((cobranca.meio, cobranca.parcelas, cobranca.acrescimo), ("cartao", 1, 0))
        self.assertIn("· kits", api.links[0][3])
        self.assertContains(self.client.get(url), "Aguardando pagamento<span class=\"oculto\"> no cartão</span>")
        self.assertContains(self.client.get(reverse("pedidos:kit_situacao", args=[pedido.numero])), "Pagar no C6")
        self.assertContains(self.client.get(reverse("pedidos:meus_kits")), "Ver o pagamento")
