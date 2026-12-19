"""Cupom de kit na compra de ingressos (HU-165): vários cupons no mesmo pedido, só na Inteira, um por ingresso."""
from django.urls import reverse
from django.utils import timezone

from cupons.models import Cupom, UsoCupom
from eventos.models import JanelaVenda
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos.models import Pedido
from tests.test_kits_compra import ComKitAVenda


class CupomDeKitNaCompra(ComKitAVenda):
    def setUp(self):
        super().setUp()
        pedido = self.reservar(1)
        self.client.post(reverse("pedidos:kit_pedido", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-kit", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        self.cupons = list(Cupom.objects.filter(kit_vendido__pedido=pedido).order_by("pk"))
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS).update(estado_manual=JanelaVenda.Manual.ABERTA)

    def aplicar(self, cupom):
        return self.client.post(reverse("pedidos:carrinho"), {"acao": "cupom", "codigo": cupom.codigo}, follow=True)

    def test_dois_cupons_do_kit_no_mesmo_pedido(self):
        cem, vinte = self.cupons
        self.assertEqual((cem.titular, cem.vale_para, cem.limite_usos), (self.maria, "so_inteira", 5))
        Cupom.objects.filter(pk=cem.pk).update(usos_feitos=2)  # restam 3 usos de 100%
        self.adicionar(5, 0)
        r = self.aplicar(cem)
        self.assertContains(r, f"Cupom {cem.codigo.upper()} aplicado a 3 ingressos.")
        r = self.aplicar(vinte)
        self.assertContains(r, f"Cupom {vinte.codigo.upper()} aplicado a 2 ingressos.")
        self.assertContains(r, "5 de 5 ingressos com desconto")
        self.carrinho(acao="continuar")
        pedido = Pedido.objects.filter(comprador=self.maria, tipo=Pedido.Tipo.INGRESSOS).get()
        # 5 × R$ 80,00 = R$ 400,00; 3 grátis (R$ 240,00) + 2 × 20% (R$ 32,00) = R$ 272,00 de desconto.
        self.assertEqual((pedido.subtotal, pedido.desconto, pedido.total), (400, 272, 128))
        self.assertEqual(UsoCupom.objects.filter(pedido=pedido).exclude(situacao="devolvido").count(), 5)
        cem.refresh_from_db()
        self.assertEqual(cem.usos_feitos, 5)

    def test_cupom_de_kit_nao_vale_na_meia(self):
        self.adicionar(0, 1)
        r = self.aplicar(self.cupons[0])
        self.assertContains(r, "Cupom não disponível para esta compra: vale só na Inteira")
