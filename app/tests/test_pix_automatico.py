"""Pix Automático do kit — HU-184 (Jornada 3, parcelas mensais, cupons suspensos na parcela em atraso)."""
import hashlib
import hmac
import json
from datetime import date, timedelta
from decimal import Decimal

from django.core import mail
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from configuracoes import conta as tela_conta
from configuracoes.models import ContaRecebimento
from cupons.models import Cupom
from eventos.models import Sessao
from financeiro import reembolsos
from pagamentos import pix_automatico as pa
from pagamentos.cobranca_api import ApiSimulada
from pagamentos.models import Cobranca, ParcelaPix, RecorrenciaPix
from pagamentos.servicos import expirar_pedido, processar_aviso
from pedidos.carrinho import motivo_do_cupom
from pedidos.models import Pedido
from tests.test_kits_compra import ComKitAVenda

SEGREDO = "segredo-de-teste"


class Plano(ComKitAVenda):
    def test_parcelas_iguais_com_ajuste_na_primeira_e_fim_de_mes(self):
        p = pa.plano(Decimal("250.00"), 3, date(2027, 1, 31))
        self.assertEqual((p.primeira, p.parcela), (Decimal("83.34"), Decimal("83.33")))
        self.assertEqual(p.vencimentos, [date(2027, 2, 28), date(2027, 3, 31)])
        self.assertEqual(p.texto, "1ª parcela agora de R$ 83,34 + 2 parcelas mensais de R$ 83,33, de 28/02/2027 a 31/03/2027")
        self.assertEqual(pa.plano(Decimal("100"), 2, date(2027, 1, 10)).texto,
                         "1ª parcela agora de R$ 50,00 + 1 parcela mensal de R$ 50,00, em 10/02/2027")


@override_settings(COBRANCA_AVISO_SEGREDO=SEGREDO)
class ComPixAutomatico(ComKitAVenda):
    def setUp(self):
        super().setUp()
        ContaRecebimento.objects.update(banco="c6", kits_pix_automatico=True, pix_automatico_parcelas_max=6)
        self.agora = timezone.now()
        Sessao.objects.filter(pk=self.sessao.pk).update(inicio=self.agora + timedelta(days=100))

    def url_pedido(self, pedido):
        return reverse("pedidos:kit_pedido", args=[pedido.numero])

    def aderir(self, n=3):
        pedido = self.reservar()
        self.client.post(self.url_pedido(pedido), {"acao": "pagar", "meio": "pix_auto", "parcelas_pa": str(n)})
        return Pedido.objects.get(pk=pedido.pk)

    def pagar_primeira(self, pedido):
        cobranca = Cobranca.objects.get(pedido=pedido, meio="pix_auto")
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(processar_aviso(f"ev-{pedido.pk}", cobranca.id_externo, cobranca.valor_cobrado, {}, self.agora),
                             "processado")
        return RecorrenciaPix.objects.get(cobranca=cobranca)

    def enviar(self, corpo):
        bruto = json.dumps(corpo, separators=(",", ":")).encode()
        assinatura = "sha256=" + hmac.new(SEGREDO.encode(), bruto, hashlib.sha256).hexdigest()
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(reverse("aviso_pix"), bruto, content_type="application/json", HTTP_X_SIGNATURE=assinatura)


class Opcoes(ComPixAutomatico):
    def test_param_no_maximo_e_na_primeira_sessao(self):
        pedido = self.reservar()
        # 1ª sessão em 100 dias: a última parcela vence até 93 dias depois de hoje → até 4x.
        self.assertEqual([p.n for p in pa.opcoes(pedido, self.agora)], [2, 3, 4])
        ContaRecebimento.objects.update(pix_automatico_parcelas_max=3)
        self.assertEqual([p.n for p in pa.opcoes(pedido, self.agora)], [2, 3])
        Sessao.objects.filter(pk=self.sessao.pk).update(inicio=self.agora + timedelta(days=20))
        self.assertEqual(pa.opcoes(pedido, self.agora), [])

    def test_so_no_c6_ligado_e_com_cpf(self):
        pedido = self.reservar()
        ContaRecebimento.objects.update(kits_pix_automatico=False)
        self.assertEqual(pa.opcoes(pedido, self.agora), [])
        ContaRecebimento.objects.update(kits_pix_automatico=True)
        type(self.maria).objects.filter(pk=self.maria.pk).update(cpf=None)
        pedido.refresh_from_db()
        self.assertEqual(pa.opcoes(pedido, self.agora), [])
        self.assertContains(self.client.get(self.url_pedido(pedido)), "precisa do CPF no seu cadastro")

    def test_conta_recusa_fora_do_c6(self):
        c = ContaRecebimento.objects.get()
        dados = tela_conta.dados_de(c) | {"arquivos": {}, "banco": "sicoob", "kits_pix_automatico": True}
        self.assertIn("pix_automatico", tela_conta.validar(dados, c))
        dados |= {"banco": "c6", "pix_automatico_parcelas_max": "7"}
        erros = tela_conta.validar(dados, c)
        self.assertNotIn("pix_automatico", erros)
        self.assertEqual(erros["pix_automatico_parcelas_max"], "Escolha de 2 a 6 parcelas")


class Adesao(ComPixAutomatico):
    def test_tela_mostra_o_meio_e_as_parcelas(self):
        pedido = self.reservar()
        r = self.client.get(self.url_pedido(pedido))
        self.assertContains(r, "Pix Automático em até 4x")
        self.assertContains(r, 'value="pix_auto"')
        self.assertContains(r, "1ª parcela agora de R$ 83,34 + 2 parcelas mensais de R$ 83,33")
        self.assertContains(r, '<select id="id-parcelas-pa" name="parcelas_pa">')
        self.assertContains(r, ">3 parcelas · 1ª de R$ 83,34</option>")

    def test_qr_da_primeira_parcela_autoriza_a_recorrencia(self):
        pedido = self.aderir(3)
        self.assertEqual((pedido.situacao, pedido.meio_pagamento), ("aguardando", "pix_auto"))
        cobranca = Cobranca.objects.get(pedido=pedido)
        self.assertEqual((cobranca.meio, cobranca.parcelas, cobranca.valor_cobrado), ("pix_auto", 3, Decimal("83.34")))
        rec = cobranca.recorrencia
        self.assertEqual((rec.situacao, rec.parcelas, rec.valor_parcela), ("aguardando", 3, Decimal("83.33")))
        self.assertTrue(rec.id_rec.startswith("RR"))
        self.assertEqual(rec.data_final, pa.mais_meses(timezone.localdate(self.agora), 2))
        r = self.client.get(self.url_pedido(pedido))
        self.assertContains(r, "Pix Automático · 1ª parcela")
        self.assertContains(r, "o app do seu banco pede a autorização das próximas parcelas")
        self.assertContains(r, "R$ 83,34")

    def test_banco_sem_qr_composto_recusa(self):
        class SemQr(ApiSimulada):
            def qr_recorrencia(self, id_rec, txid):
                return ""

        pedido = self.reservar()
        api = SemQr()
        from pedidos import compra as pc

        cobranca, erro = pc.gerar_pix_automatico(pedido, api, self.agora, 2)
        with self.captureOnCommitCallbacks(execute=True):
            pass
        self.assertEqual((cobranca, erro), (None, "recusa"))
        self.assertEqual(RecorrenciaPix.objects.get().situacao, "falhou")
        self.assertEqual(Cobranca.objects.get().situacao, "falhou")

    def test_primeira_parcela_paga_libera_cupons_e_agenda_as_proximas(self):
        pedido = self.aderir(3)
        mail.outbox.clear()
        rec = self.pagar_primeira(pedido)
        pedido.refresh_from_db()
        rec.refresh_from_db()
        self.assertEqual((pedido.situacao, rec.situacao), ("confirmado", "ativa"))
        self.assertEqual(Cupom.objects.filter(kit_vendido__pedido=pedido, situacao="ativo").count(), 2)
        hoje = timezone.localdate(self.agora)
        self.assertEqual([(p.numero, p.vencimento, p.situacao) for p in rec.parcelas_pix.all()],
                         [(2, pa.mais_meses(hoje, 1), "agendada"), (3, pa.mais_meses(hoje, 2), "agendada")])
        r = self.client.get(self.url_pedido(pedido))
        self.assertContains(r, "1ª parcela do Pix Automático recebida")
        meus = self.client.get(reverse("pedidos:meus_kits"))
        self.assertContains(meus, "Pix Automático · 1 de 3 parcelas pagas · próxima de R$ 83,33")

    def test_pedido_expirado_cancela_a_recorrencia(self):
        pedido = self.aderir(2)
        api = ApiSimulada()
        Pedido.objects.filter(pk=pedido.pk).update(pagamento_expira_em=self.agora - timedelta(seconds=1))
        with self.captureOnCommitCallbacks(execute=True):
            self.assertTrue(expirar_pedido(pedido.pk, self.agora, api))
        rec = RecorrenciaPix.objects.get()
        self.assertEqual(rec.situacao, "cancelada")
        self.assertIn(rec.id_rec, api.cancelados)


class Parcelas(ComPixAutomatico):
    def setUp(self):
        super().setUp()
        self.pedido = self.aderir(3)
        self.rec = self.pagar_primeira(self.pedido)
        self.p2 = self.rec.parcelas_pix.get(numero=2)

    def test_agenda_no_banco_3_dias_antes(self):
        api = ApiSimulada()
        antes = timezone.make_aware(timezone.datetime.combine(self.p2.vencimento - timedelta(days=4), timezone.datetime.min.time()))
        self.assertEqual(pa.agendar_parcelas(antes, api), 0)
        tres = antes + timedelta(days=1)
        self.assertEqual(pa.agendar_parcelas(tres, api), 1)
        self.p2.refresh_from_db()
        self.assertEqual(self.p2.situacao, "enviada")
        self.assertEqual(api.criados[self.p2.txid], Decimal("83.33"))

    def test_parcela_nao_paga_suspende_cupons_e_pix_avulso_libera(self):
        mail.outbox.clear()
        r = self.enviar({"event": "pix_automatico.cobranca", "id": self.p2.txid, "status": "baixado"})
        self.assertEqual(r.json()["resultado"], "processado")
        self.p2.refresh_from_db()
        self.assertEqual(self.p2.situacao, "atraso")
        cupons = Cupom.objects.filter(kit_vendido__pedido=self.pedido)
        self.assertEqual(set(cupons.values_list("situacao", flat=True)), {"suspenso"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("parcela 2/3 não foi paga", mail.outbox[0].subject)
        self.assertIn(reverse("pedidos:meus_kits"), mail.outbox[0].body)
        self.assertEqual(motivo_do_cupom(cupons.first(), None, self.maria, self.agora),
                         "Cupom suspenso: há parcela do Pix Automático do kit em atraso")
        meus = self.client.get(reverse("pedidos:meus_kits"))
        self.assertContains(meus, "Parcela 2/3 em atraso.")
        self.assertContains(meus, "Suspenso")
        url = reverse("pedidos:kit_parcela", args=[self.p2.pk])
        self.assertContains(meus, url)
        self.assertContains(self.client.get(url), "Gerar Pix de R$ 83,33")
        self.client.post(url, {"acao": "gerar"})
        self.p2.refresh_from_db()
        self.assertTrue(self.p2.txid_avulso)
        self.assertContains(self.client.get(url), "Copiar código Pix")
        pago = {"event": "pix.atualizada", "id": self.p2.txid_avulso, "status": "liquidado", "valor": "83.33",
                "confirmado": True}
        self.assertEqual(self.enviar(pago).json()["resultado"], "processado")
        self.assertEqual(self.enviar(pago).json()["resultado"], "processado")  # reenvio: o resultado gravado
        self.p2.refresh_from_db()
        self.assertEqual(self.p2.situacao, "paga")
        self.assertEqual(set(cupons.values_list("situacao", flat=True)), {"ativo"})

    def test_parcelas_pagas_pelo_banco_concluem(self):
        p3 = self.rec.parcelas_pix.get(numero=3)
        divergente = {"event": "pix_automatico.cobranca", "id": p3.txid, "status": "liquidado", "valor": "10.00"}
        self.assertEqual(self.enviar(divergente).json()["resultado"], "divergente")
        for p in (self.p2, p3):
            corpo = {"event": "pix_automatico.cobranca", "id": p.txid, "status": "liquidado", "valor": "83.33",
                     "end_to_end": p.numero}
            # Chave = evento:txid:status: o aviso divergente da 3ª já ocupou a chave; a 2ª é paga.
            self.enviar(corpo)
        self.rec.refresh_from_db()
        self.assertEqual(self.rec.situacao, "ativa")
        self.assertEqual(list(self.rec.parcelas_pix.values_list("situacao", flat=True)), ["paga", "agendada"])
        pa.paga(p3, self.agora)
        self.rec.refresh_from_db()
        self.assertEqual(self.rec.situacao, "concluida")

    def test_autorizacao_cancelada_pelo_pagador_vira_atraso_no_vencimento(self):
        r = self.enviar({"event": "pix_automatico.recorrencia", "id": self.rec.id_rec, "status": "baixado"})
        self.assertEqual(r.json()["resultado"], "processado")
        self.rec.refresh_from_db()
        self.assertTrue(self.rec.cancelada_pelo_pagador)
        no_dia = timezone.make_aware(timezone.datetime.combine(self.p2.vencimento, timezone.datetime.min.time()))
        with self.captureOnCommitCallbacks(execute=True):
            pa.agendar_parcelas(no_dia, ApiSimulada())
        self.p2.refresh_from_db()
        self.assertEqual(self.p2.situacao, "atraso")
        self.assertContains(self.client.get(reverse("pedidos:meus_kits")), "autorização cancelada no banco")

    def test_reembolso_devolve_so_o_pago_e_cancela_a_recorrencia(self):
        api = ApiSimulada()
        with self.captureOnCommitCallbacks(execute=True):
            r = reembolsos.manual(self.pedido, [], self.adm, "Pedido da compradora", self.agora, api)
        self.assertEqual(r.valor, Decimal("83.34"))
        self.rec.refresh_from_db()
        self.assertEqual(self.rec.situacao, "cancelada")
        self.assertEqual(set(self.rec.parcelas_pix.values_list("situacao", flat=True)), {ParcelaPix.Situacao.CANCELADA})
        self.assertIn(self.rec.id_rec, api.cancelados)
