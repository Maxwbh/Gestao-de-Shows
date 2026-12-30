"""Retomada dos e-mails (revisão dos e-mails de compra, EM-01 e EM-02): a tentativa que falhou nunca vai
ao endereço antigo depois da correção, e cada reenvio é retomado pela própria chave."""
from datetime import timedelta
from unittest import mock

from django.core import mail
from django.utils import timezone

from comunicacao.lembretes import retomar_transacionais
from comunicacao.models import EnvioEmail
from pedidos import correcao, emissao
from pedidos.tasks import retomar_emissoes
from tests.test_emissao import Pago
from tests.test_kits_compra import ComKitAVenda

FALHA = mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("smtp fora"))


class CorrecaoDepoisDaFalha(Pago):
    def setUp(self):
        super().setUp()
        with FALHA:
            self.pedido = self.pagar(1, 0)
        self.ing = self.ingressos(self.pedido)[0]
        self.antigo = self.ing.participante_email
        self.falho = EnvioEmail.objects.get(ingresso=self.ing)
        self.assertEqual((self.falho.situacao, self.falho.destinatario_email), ("falhou", self.antigo))

    def corrigir(self, email):
        with self.captureOnCommitCallbacks(execute=True):
            c, erros = correcao.corrigir(self.pedido, self.ing.pk, self.pedido.comprador, {"nome": "Ana Clara", "email": email})
        self.assertEqual(erros, {})
        return c

    def test_retomada_nunca_manda_ao_endereco_antigo(self):
        mail.outbox.clear()
        self.corrigir("ana.nova@exemplo.test")
        self.assertEqual([m.to for m in mail.outbox], [["ana.nova@exemplo.test"]])
        self.falho.refresh_from_db()
        self.assertEqual(self.falho.situacao, "cancelado")  # o histórico de A fica
        retomar_emissoes()
        retomar_emissoes()
        self.assertEqual([m.to for m in mail.outbox], [["ana.nova@exemplo.test"]])

    def test_guarda_no_envio_mesmo_sem_a_correcao_cancelar(self):
        self.corrigir("ana.nova@exemplo.test")
        EnvioEmail.objects.filter(pk=self.falho.pk).update(situacao="falhou")  # como se a correção não tivesse cancelado
        mail.outbox.clear()
        self.assertEqual(retomar_emissoes()["reenviados"], 0)
        self.assertEqual(mail.outbox, [])
        self.falho.refresh_from_db()
        self.assertEqual(self.falho.situacao, "cancelado")

    def test_duas_correcoes_e_falha_tambem_no_segundo(self):
        with FALHA:
            self.corrigir("b@exemplo.test")
        self.ing.refresh_from_db()
        from pedidos.models import CorrecaoParticipante

        CorrecaoParticipante.objects.all().delete()  # libera a 2ª correção neste teste
        mail.outbox.clear()
        self.corrigir("c@exemplo.test")
        retomar_emissoes()
        self.assertEqual([m.to for m in mail.outbox], [["c@exemplo.test"]])
        self.assertEqual(set(EnvioEmail.objects.filter(ingresso=self.ing).exclude(destinatario_email="c@exemplo.test")
                             .values_list("situacao", flat=True)), {"cancelado"})


class ReenvioRetomadoPelaChave(Pago):
    def test_reenvio_falho_e_retomado_e_contado_certo(self):
        pedido = self.pagar(1, 0)
        ing = self.ingressos(pedido)[0]
        with FALHA:
            self.assertEqual(emissao.enviar(ing.pk, chave="reenvio:abc"), "falhou")
        mail.outbox.clear()
        self.assertEqual(retomar_emissoes()["reenviados"], 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(EnvioEmail.objects.get(chave_idempotencia=f"ingresso:{ing.pk}:reenvio:abc").situacao, "enviado")
        self.assertEqual(retomar_emissoes()["reenviados"], 0)

    def test_transporte_que_devolve_zero_e_falha(self):
        pedido = self.pagar(1, 0)
        ing = self.ingressos(pedido)[0]
        with mock.patch("django.core.mail.EmailMessage.send", return_value=0):
            self.assertEqual(emissao.enviar(ing.pk, chave="reenvio:zero"), "falhou")


class CuponsDoKitRetomados(ComKitAVenda):
    def test_falha_nos_cupons_e_refeita_pela_varredura(self):
        from decimal import Decimal

        from django.urls import reverse

        from pagamentos.models import Cobranca
        from pagamentos.servicos import processar_aviso

        pedido = self.reservar()
        self.client.post(reverse("pedidos:kit_pedido", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with FALHA, self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-r", cobranca.id_externo, Decimal("250"), {}, timezone.now())
        envio = EnvioEmail.objects.get(pedido=pedido, modelo__codigo="cupons_kit")
        self.assertEqual(envio.situacao, "falhou")
        mail.outbox.clear()
        self.assertEqual(retomar_transacionais(), 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Recebemos R$ 250,00 pelo Kit Família", mail.outbox[0].body)
        self.assertEqual(retomar_transacionais(), 0)


class LembreteRetomado(Pago):
    def test_falta_pagar_que_nao_se_aplica_mais_e_cancelado(self):
        pedido = self.ate_pagamento(1, 0)
        with FALHA, self.captureOnCommitCallbacks(execute=True):
            from django.urls import reverse

            self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        envio = EnvioEmail.objects.get(chave_idempotencia=f"pedido:{pedido.pk}:aguardando")
        self.assertEqual(envio.situacao, "falhou")
        type(pedido).objects.filter(pk=pedido.pk).update(situacao="confirmado")
        self.assertEqual(retomar_transacionais(timezone.now() + timedelta(minutes=5)), 0)
        envio.refresh_from_db()
        self.assertEqual(envio.situacao, "cancelado")
