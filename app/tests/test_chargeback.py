"""Chargeback registrado pelo Financeiro (HU-084): bloqueio, aviso, caixa e resultado da contestação."""
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from eventos.models import Sessao
from financeiro import painel
from financeiro.models import Chargeback
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos.models import Ingresso, Pedido
from portaria.models import Entrada
from privacidade.models import RegistroAuditoria
from tests.test_compra import Comprador


class Base(Comprador):
    def setUp(self):
        super().setUp()
        self.pedido = self.pago(meio="cartao")
        self.client.force_login(self.adm)

    def pago(self, meio):
        pedido = self.ate_pagamento(2, 0)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        Cobranca.objects.filter(pk=cobranca.pk).update(meio=meio)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso(f"ev-{pedido.pk}", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        pedido.refresh_from_db()
        return pedido

    def registrar(self, **dados):
        base = {"pedido": self.pedido.numero, "valor": "160,00", "avisado_em": timezone.localdate().strftime("%d/%m/%Y"),
                "motivo": "Código 4837: portador não reconhece a compra"}
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(reverse("financeiro:chargeback_novo"), {**base, **dados})


class Registro(Base):
    def test_registra_bloqueia_e_avisa(self):
        ingressos = list(Ingresso.objects.filter(item__pedido=self.pedido))
        self.assertEqual(len(ingressos), 2)
        mail.outbox.clear()
        r = self.registrar()
        cb = Chargeback.objects.get()
        self.assertRedirects(r, reverse("financeiro:chargeback", args=[cb.pk]))
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.situacao, Pedido.Situacao.CHARGEBACK)
        self.assertEqual({i.situacao for i in Ingresso.objects.filter(item__pedido=self.pedido)}, {Ingresso.Situacao.CANCELADO})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(f"#{self.pedido.numero}", mail.outbox[0].subject)
        self.assertNotIn("maria@exemplo.test", mail.outbox[0].body)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="financeiro.chargeback_registrar").exists())
        # Sai do caixa: o painel financeiro não conta mais o pedido.
        self.assertEqual(painel.resultado(self.e, painel.Periodo()).pagos, 0)
        lista = self.client.get(reverse("financeiro:chargebacks"))
        self.assertContains(lista, f"#{self.pedido.numero}")
        # Plano de UX, E2: motivo e próxima ação na lista.
        self.assertContains(lista, "Código 4837: portador não reconhece")
        self.assertContains(lista, "Responder ao banco e registrar o resultado · aberto há 0 dias")

    def test_ingresso_ja_usado_continua_usado(self):
        ingresso = Ingresso.objects.filter(item__pedido=self.pedido).first()
        Ingresso.objects.filter(pk=ingresso.pk).update(situacao=Ingresso.Situacao.USADO)
        self.registrar()
        ingresso.refresh_from_db()
        self.assertEqual(ingresso.situacao, Ingresso.Situacao.USADO)
        self.assertEqual(len(Chargeback.objects.get().bloqueados["ingressos"]), 1)

    def test_validacoes_e_so_cartao(self):
        self.assertContains(self.registrar(valor="999,00"), "passa do total")
        self.assertContains(self.registrar(avisado_em="31/02/2026"), "dd/mm/aaaa")
        self.assertContains(self.registrar(motivo=""), "Informe o motivo")
        self.assertFalse(Chargeback.objects.exists())
        Cobranca.objects.filter(pedido=self.pedido).update(meio="pix")
        tela = self.client.get(reverse("financeiro:chargeback_novo"), {"pedido": self.pedido.numero})
        self.assertContains(tela, "não foi pago com cartão")

    def test_so_financeiro_e_administrador(self):
        self.client.force_login(self.u)
        self.assertEqual(self.client.get(reverse("financeiro:chargebacks")).status_code, 403)


class Resultado(Base):
    def setUp(self):
        super().setUp()
        self.registrar()
        self.cb = Chargeback.objects.get()

    def test_ganho_reverte_tudo(self):
        self.client.post(reverse("financeiro:chargeback", args=[self.cb.pk]), {"acao": "ganho", "nota": "Banco aceitou a defesa"})
        self.cb.refresh_from_db()
        self.pedido.refresh_from_db()
        self.assertEqual(self.cb.situacao, Chargeback.Situacao.GANHO)
        self.assertEqual(self.pedido.situacao, Pedido.Situacao.CONFIRMADO)
        self.assertEqual({i.situacao for i in Ingresso.objects.filter(item__pedido=self.pedido)}, {Ingresso.Situacao.DISPONIVEL})
        self.assertEqual(painel.resultado(self.e, painel.Periodo()).pagos, 160)

    def test_perdido_devolve_os_lugares(self):
        antes = Sessao.objects.get(pk=self.sessao.pk).ocupados
        self.client.post(reverse("financeiro:chargeback", args=[self.cb.pk]), {"acao": "perdido"})
        self.cb.refresh_from_db()
        self.assertEqual(self.cb.situacao, Chargeback.Situacao.PERDIDO)
        self.assertEqual(Sessao.objects.get(pk=self.sessao.pk).ocupados, antes - 2)
        self.assertFalse(Entrada.objects.exists())
        # Decidido não decide de novo.
        self.client.post(reverse("financeiro:chargeback", args=[self.cb.pk]), {"acao": "ganho"})
        self.cb.refresh_from_db()
        self.assertEqual(self.cb.situacao, Chargeback.Situacao.PERDIDO)
