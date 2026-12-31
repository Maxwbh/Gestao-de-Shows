"""Conciliação pedido × banco (HU-083): divergências, reaproveitamento, resolução e aviso diário."""
from datetime import timedelta
from decimal import Decimal

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from financeiro import conciliacao as cc
from financeiro.models import Divergencia
from pagamentos.models import Cobranca
from pagamentos.servicos import FalhaTemporaria, processar_aviso
from tests.test_compra import Comprador

T = Divergencia.Tipo


class ApiFalsa:
    def __init__(self):
        self.pix, self.links, self.recebidos, self.falha = {}, {}, [], set()

    def consultar_pix(self, txid):
        if txid in self.falha:
            raise FalhaTemporaria("tempo esgotado")
        return self.pix.get(txid, {"pago": False, "status": "ativa", "valor": None})

    def consultar_link(self, id_link):
        return self.links.get(id_link, {"pago": False, "status": "ativo", "valor": None})

    def consultar_pix_automatico(self, txid):
        return {"pago": False, "status": "ativa", "valor": None}

    def pix_recebidos(self, inicio, fim):
        return self.recebidos


class Base(Comprador):
    def setUp(self):
        super().setUp()
        self.api = ApiFalsa()
        self.hoje = timezone.localdate()

    def cobranca(self, paga=True):
        pedido = self.ate_pagamento(2, 0)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        c = Cobranca.objects.get(pedido=pedido)
        if paga:
            with self.captureOnCommitCallbacks(execute=True):
                processar_aviso(f"ev-{pedido.pk}", c.id_externo, c.valor_cobrado, {}, timezone.now())
            c.refresh_from_db()
        return c

    def conciliar(self):
        return cc.conciliar(self.hoje, self.hoje, self.api)


class Divergencias(Base):
    def test_bate_sem_divergencia(self):
        c = self.cobranca()
        self.api.pix[c.id_externo] = {"pago": True, "status": "liquidado", "valor": c.valor_cobrado}
        conc = self.conciliar()
        self.assertEqual((conc.conferidas, conc.novas), (1, 0))
        self.assertFalse(Divergencia.objects.exists())

    def test_pago_no_banco_e_nao_no_sistema(self):
        c = self.cobranca(paga=False)
        self.api.pix[c.id_externo] = {"pago": True, "status": "liquidado", "valor": c.valor_cobrado}
        self.conciliar()
        d = Divergencia.objects.get()
        self.assertEqual((d.tipo, d.pedido_id), (T.PAGO_NO_BANCO, c.pedido_id))

    def test_nao_pago_no_banco(self):
        self.cobranca()
        self.conciliar()
        self.assertEqual(Divergencia.objects.get().tipo, T.NAO_PAGO_NO_BANCO)

    def test_valor_diferente(self):
        c = self.cobranca()
        self.api.pix[c.id_externo] = {"pago": True, "status": "liquidado", "valor": c.valor_cobrado - Decimal("10")}
        self.conciliar()
        d = Divergencia.objects.get()
        self.assertEqual(d.tipo, T.VALOR)
        self.assertEqual(d.valor_banco, c.valor_cobrado - Decimal("10"))

    def test_pix_sem_pedido_e_falha_de_consulta(self):
        c = self.cobranca()
        self.api.falha.add(c.id_externo)
        self.api.recebidos = [{"txid": "", "e2eid": "E123", "valor": Decimal("50"), "horario": timezone.now()},
                              {"txid": c.id_externo, "e2eid": "E124", "valor": c.valor_cobrado, "horario": timezone.now()}]
        conc = self.conciliar()
        self.assertEqual(conc.recebidos, 2)
        self.assertEqual(sorted(Divergencia.objects.values_list("tipo", flat=True)), sorted([T.NAO_CONSULTADO, T.SEM_PEDIDO]))

    def test_repetir_nao_duplica_e_fecha_a_que_voltou_a_bater(self):
        c = self.cobranca()
        self.conciliar()
        self.assertEqual(self.conciliar().novas, 0)
        self.assertEqual(Divergencia.objects.count(), 1)
        self.api.pix[c.id_externo] = {"pago": True, "status": "liquidado", "valor": c.valor_cobrado}
        self.conciliar()
        d = Divergencia.objects.get()
        self.assertIsNotNone(d.resolvida_em)
        self.assertEqual(d.nota, cc.NOTA_AUTOMATICA)

    def test_periodo_maximo(self):
        with self.assertRaises(cc.PeriodoInvalido):
            cc.conciliar(self.hoje - timedelta(days=31), self.hoje, self.api)
        with self.assertRaises(cc.PeriodoInvalido):
            cc.conciliar(self.hoje, self.hoje - timedelta(days=1), self.api)


class Tela(Base):
    def test_tela_resolver_e_permissao(self):
        self.cobranca()
        self.conciliar()
        d = Divergencia.objects.get()
        self.client.force_login(self.u)
        self.assertEqual(self.client.get(reverse("financeiro:conciliacao")).status_code, 403)
        self.client.force_login(self.adm)
        r = self.client.get(reverse("financeiro:conciliacao"))
        self.assertContains(r, "Abertas (1)")
        self.assertContains(r, f"#{d.pedido.numero}")
        self.assertContains(r, "Origem: conciliação de")  # plano de UX, E2
        url = reverse("financeiro:resolver_divergencia", args=[d.pk])
        self.client.post(url, {"nota": "ok"})
        d.refresh_from_db()
        self.assertIsNone(d.resolvida_em)
        self.client.post(url, {"nota": "Estorno feito no banco em 20/12"})
        d.refresh_from_db()
        self.assertEqual(d.resolvida_por, self.adm)
        self.assertContains(self.client.get(reverse("financeiro:conciliacao") + "?aba=resolvidas"), "Estorno feito")

    def test_conciliar_pela_tela(self):
        self.client.force_login(self.adm)
        r = self.client.post(reverse("financeiro:conciliacao"), {"acao": "conciliar", "de": "01/01/2020", "ate": "31/12/2020"})
        self.assertContains(r, "Escolha até 31 dias")
        hoje = self.hoje.strftime("%d/%m/%Y")
        r = self.client.post(reverse("financeiro:conciliacao"), {"acao": "conciliar", "de": hoje, "ate": hoje})
        self.assertRedirects(r, reverse("financeiro:conciliacao"))


class Automatica(Base):
    def test_confere_ontem_e_avisa(self):
        c = self.cobranca()
        mail.outbox.clear()
        amanha = timezone.now() + timedelta(days=1)
        conc = cc.automatica(self.api, agora=amanha)
        self.assertEqual((conc.de, conc.novas), (self.hoje, 1))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("1 divergência", mail.outbox[0].subject)
        self.assertNotIn(c.pedido.comprador.email, mail.outbox[0].body)
        mail.outbox.clear()
        cc.automatica(self.api, agora=amanha)
        self.assertEqual(len(mail.outbox), 0)
