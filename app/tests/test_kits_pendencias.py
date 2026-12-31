"""Pendências do EP14 implementadas em 30/12/2026: lembrete do desconto a definir (HU-162) e, nas vendas do kit,
filtro por titular, CSV e reenvio do e-mail dos cupons (HU-167)."""
from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace

from django.core import mail
from django.test import SimpleTestCase
from django.utils import timezone

from comunicacao import lembretes
from comunicacao.models import EnvioEmail
from configuracoes.models import Produtora
from eventos.models import Evento, JanelaVenda
from kits.models import ItemKit
from pedidos.models import Pedido
from tests.test_kits_tela import ComKits


class VendasDoKit(ComKits):
    def setUp(self):
        super().setUp()
        _, self.kit = self.criar()
        self.comprador()
        self.client.post(self.url("kit_emitir", self.kit.pk), {"email": "maria@exemplo.test", "confirmar": "1"})
        self.pedido = Pedido.objects.get(tipo=Pedido.Tipo.KITS)
        mail.outbox.clear()

    def test_filtro_por_titular(self):
        r = self.client.get(self.url("kit_editar", self.kit.pk), {"titular": "MARIA"})
        self.assertContains(r, f"#{self.pedido.numero}")
        self.assertContains(r, "1 de 1 venda para “MARIA”")
        r = self.client.get(self.url("kit_editar", self.kit.pk), {"titular": "ninguem"})
        self.assertNotContains(r, f"#{self.pedido.numero}")
        self.assertContains(r, "Nenhuma venda para esse titular.")

    def test_csv_das_vendas(self):
        r = self.client.get(self.url("kit_editar", self.kit.pk), {"formato": "csv"})
        self.assertEqual(r["Content-Type"], "text/csv; charset=utf-8")
        self.assertIn(f'vendas-kit-{self.kit.pk}.csv', r["Content-Disposition"])
        texto = r.content.decode()
        self.assertIn("Pedido;Titular;E-mail;Data;Situação;Cupom;Desconto;Usos feitos;Limite de usos;Situação do cupom", texto)
        self.assertIn("Sem cobrança", texto)
        self.assertIn("FAM26-", texto)
        self.assertIn(";100%;0;5;", texto)
        self.assertIn(";20%;0;10;", texto)
        vazio = self.client.get(self.url("kit_editar", self.kit.pk), {"formato": "csv", "titular": "ninguem"}).content.decode()
        self.assertNotIn("FAM26-", vazio)

    def test_reenviar_email_dos_cupons(self):
        r = self.client.get(self.url("kit_editar", self.kit.pk))
        self.assertContains(r, f'value="reenviar-{self.pedido.pk}"')
        r = self.client.post(self.url("kit_editar", self.kit.pk), {"acao": f"reenviar-{self.pedido.pk}"}, follow=True)
        self.assertContains(r, f"E-mail dos cupons do pedido #{self.pedido.numero} reenviado ao titular.")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["maria@exemplo.test"])
        self.assertIn("FAM26-", mail.outbox[0].body)
        self.assertEqual(EnvioEmail.objects.filter(chave_idempotencia__contains=":reenvio:").count(), 1)
        self.assertEqual(self.client.post(self.url("kit_editar", self.kit.pk), {"acao": "reenviar-999999"}).status_code, 404)


class LembreteDescontoPendente(ComKits):
    """HU-162: 7 e 1 dia antes da abertura agendada da venda de ingressos, enquanto houver desconto a definir."""

    def setUp(self):
        super().setUp()
        _, self.kit = self.criar()
        ultimo = ItemKit.objects.filter(kit=self.kit).order_by("-pk").first()
        ItemKit.objects.filter(pk=ultimo.pk).update(tipo_desconto="a_definir", valor_desconto=None)
        Evento.objects.filter(pk=self.e.pk).update(status=Evento.Status.PUBLICADO)
        self.abertura = timezone.now() + timedelta(days=10)
        JanelaVenda.objects.update_or_create(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS, defaults={
            "modo": JanelaVenda.Modo.POR_DATA, "estado_manual": "", "inicio": self.abertura, "fim": None})
        mail.outbox.clear()

    def test_7_e_1_dia_antes_da_abertura(self):
        self.assertEqual(lembretes.lembrar_desconto_pendente(timezone.now()), 0)  # faltam 10 dias
        self.assertEqual(lembretes.lembrar_desconto_pendente(self.abertura - timedelta(days=6)), 1)
        m = mail.outbox[0]
        produtora = Produtora.objects.first()
        destino = produtora.email_contato if produtora and produtora.email_contato else self.e.criado_por.email
        self.assertEqual(m.to, [destino])
        self.assertIn(f"{self.e.nome}: defina o desconto dos kits", m.subject)
        self.assertIn("Kit Família: cupom 2 com desconto a definir", m.body)
        self.assertIn("?situacao=pendente", m.body)
        self.assertEqual(lembretes.lembrar_desconto_pendente(self.abertura - timedelta(days=5)), 0)  # 7 dias: uma vez só
        self.assertEqual(lembretes.lembrar_desconto_pendente(self.abertura - timedelta(hours=20)), 1)  # 1 dia
        self.assertEqual(lembretes.lembrar_desconto_pendente(self.abertura + timedelta(hours=1)), 0)  # data passou

    def test_sem_pendencia_ou_sem_data_nao_envia(self):
        ItemKit.objects.filter(kit=self.kit, tipo_desconto="a_definir").update(tipo_desconto="percentual", valor_desconto=20)
        self.assertEqual(lembretes.lembrar_desconto_pendente(self.abertura - timedelta(days=6)), 0)
        ItemKit.objects.filter(kit=self.kit, valor_desconto=20).update(tipo_desconto="a_definir", valor_desconto=None)
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS).update(modo=JanelaVenda.Modo.MANUAL)
        self.assertEqual(lembretes.lembrar_desconto_pendente(self.abertura - timedelta(days=6)), 0)
        self.assertEqual(mail.outbox, [])


class EconomiaNoCartaoPublico(SimpleTestCase):
    """Teste como comprador (30/12/2026): o cartão só mostra "Economize até" com um valor maior que zero."""

    def item(self, tipo, valor, usos):
        return SimpleNamespace(tipo_desconto=tipo, valor_desconto=valor, usos=usos)

    def test_valor_positivo_aparece(self):
        from kits.compra import economia_publica
        self.assertEqual(economia_publica([self.item("percentual", Decimal("30"), 6)], Decimal("50")), "R$ 90,00")

    def test_entrada_gratuita_ilimitado_ou_a_definir_nao_aparecem(self):
        from kits.compra import economia_publica
        self.assertIsNone(economia_publica([self.item("percentual", Decimal("40"), 4)], Decimal("0")))
        self.assertIsNone(economia_publica([self.item("percentual", Decimal("10"), None)], Decimal("50")))
        self.assertIsNone(economia_publica([self.item("a_definir", None, 5)], Decimal("50")))
        self.assertIsNone(economia_publica([self.item("percentual", Decimal("10"), 2)], None))
