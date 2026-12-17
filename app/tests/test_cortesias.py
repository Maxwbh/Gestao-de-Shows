"""Cortesias via cupom (E03, HU-035): emitir e enviar, nominal na compra, pausar, retomar, cancelar e perfis."""
from unittest import mock

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from contas.models import Perfil
from cupons import cortesias as ct
from cupons.models import Cupom
from pedidos.models import Pedido
from privacidade.models import RegistroAuditoria
from tests.test_compra import Comprador
from tests.test_eventos import membro


class ComCortesia(Comprador):
    def url(self):
        return reverse("eventos:cortesias", args=[self.e.pk])

    def emitir(self, nome="João Pires", email="Joao@Exemplo.test"):
        self.client.force_login(self.adm)
        return self.client.post(self.url(), {"acao": "emitir", "nome": nome, "email": email}, follow=True)

    def cupom(self):
        return Cupom.objects.get(origem=Cupom.Origem.CORTESIA)


class Emitir(ComCortesia):
    def test_emite_cupom_gratuito_nominal_e_manda_o_email(self):
        r = self.emitir()
        c = self.cupom()
        self.assertEqual((c.tipo_desconto, c.limite_usos, c.vale_para), ("gratuito", 1, "so_inteira"))
        self.assertEqual((c.destinatario_nome, c.destinatario_email), ("João Pires", "joao@exemplo.test"))
        self.assertIn("-CORT-", c.codigo)
        self.assertIsNotNone(c.enviado_em)
        self.assertEqual(list(c.eventos.all()), [self.e])
        self.assertContains(r, f"Cortesia {c.codigo} enviada para joao@exemplo.test.")
        self.assertContains(r, "Enviado")
        self.assertEqual(mail.outbox[0].to, ["joao@exemplo.test"])
        self.assertIn(c.codigo, mail.outbox[0].body)
        self.assertIn(f"?cupom={c.codigo}", mail.outbox[0].body)
        self.assertTrue(RegistroAuditoria.objects.filter(evento=self.e, acao="cortesia.emitir").exists())

    def test_nome_e_email_obrigatorios(self):
        r = self.emitir(nome="", email="sem-arroba")
        self.assertContains(r, "Informe o nome do convidado.")
        self.assertContains(r, "E-mail inválido.")
        self.assertFalse(Cupom.objects.filter(origem="cortesia").exists())

    def test_falha_no_email_fica_nao_enviado_e_reenviar_resolve(self):
        with mock.patch("cupons.cortesias.EmailMessage.send", side_effect=OSError("smtp fora")):
            r = self.emitir()
        c = self.cupom()
        self.assertIsNone(c.enviado_em)
        self.assertContains(r, "mas o e-mail não foi enviado")
        self.assertContains(r, "Não enviado")
        r = self.client.post(self.url(), {"acao": f"reenviar-{c.pk}"}, follow=True)
        self.assertContains(r, "reenviada para joao@exemplo.test")
        c.refresh_from_db()
        self.assertIsNotNone(c.enviado_em)
        self.assertEqual(len(mail.outbox), 1)


class NaCompra(ComCortesia):
    def setUp(self):
        super().setUp()
        self.emitir(email="maria@exemplo.test")
        self.client.logout()

    def test_so_a_conta_convidada_usa_e_paga_zero(self):
        c = self.cupom()
        outro = self.comprador("outra@exemplo.test", cpf="11144477735")
        self.client.force_login(outro)
        self.adicionar(1, 0)
        r = self.client.post(reverse("pedidos:carrinho"), {"acao": "cupom", "codigo": c.codigo}, follow=True)
        self.assertContains(r, "Cupom de cortesia de outra pessoa")
        self.client.logout()

        pedido = self.ate_pagamento(1, 0, codigo=c.codigo)
        self.assertEqual(pedido.total, 0)
        c.refresh_from_db()
        self.assertEqual(c.usos_feitos, 1)
        self.client.force_login(self.adm)
        r = self.client.get(self.url())
        self.assertContains(r, "Usado")
        self.assertContains(r, f"Pedido #{pedido.numero}")
        self.assertNotContains(r, f'value="cancelar-{c.pk}"')


class Mudar(ComCortesia):
    def setUp(self):
        super().setUp()
        self.emitir()
        self.c = self.cupom()

    def test_pausar_retomar_e_cancelar_com_confirmacao(self):
        r = self.client.post(self.url(), {"acao": f"pausar-{self.c.pk}"}, follow=True)
        self.assertContains(r, "pausada")
        self.c.refresh_from_db()
        self.assertEqual(self.c.situacao, Cupom.Situacao.PAUSADO)
        self.client.post(self.url(), {"acao": f"retomar-{self.c.pk}"})
        self.c.refresh_from_db()
        self.assertEqual(self.c.situacao, Cupom.Situacao.ATIVO)

        r = self.client.post(self.url(), {"acao": f"cancelar-{self.c.pk}"})
        self.assertContains(r, "Confirmar cancelamento")
        self.c.refresh_from_db()
        self.assertEqual(self.c.situacao, Cupom.Situacao.ATIVO)
        r = self.client.post(self.url(), {"acao": f"cancelar-{self.c.pk}", "confirmar": "1"}, follow=True)
        self.assertContains(r, "cancelada")
        self.c.refresh_from_db()
        self.assertEqual(self.c.situacao, Cupom.Situacao.CANCELADO)
        acoes = set(RegistroAuditoria.objects.filter(evento=self.e, acao__startswith="cortesia.").values_list("acao", flat=True))
        self.assertEqual(acoes, {"cortesia.emitir", "cortesia.pausar", "cortesia.retomar", "cortesia.cancelar"})

    def test_usada_nao_cancela(self):
        Cupom.objects.filter(pk=self.c.pk).update(usos_feitos=1)
        with self.assertRaises(ct.CortesiaRecusada):
            ct.mudar(self.e, self.c.pk, "cancelar", self.adm, timezone.now())
        self.c.refresh_from_db()
        self.assertEqual(self.c.situacao, Cupom.Situacao.ATIVO)

    def test_situacoes(self):
        agora = timezone.now()
        self.assertEqual(ct.situacao(self.c, agora), "enviado")
        self.c.valido_ate = agora
        self.assertEqual(ct.situacao(self.c, agora), "expirado")
        self.c.situacao = Cupom.Situacao.CANCELADO
        self.assertEqual(ct.situacao(self.c, agora), "cancelado")


class Perfis(ComCortesia):
    def test_financeiro_ve_e_nao_emite(self):
        self.emitir()
        fin = membro("fin@expressar.test", Perfil.FINANCEIRO)
        self.client.force_login(fin)
        r = self.client.get(self.url())
        self.assertContains(r, "João Pires")
        self.assertNotContains(r, "Nova cortesia")
        self.assertEqual(self.client.post(self.url(), {"acao": "emitir", "nome": "X", "email": "x@exemplo.test"}).status_code, 403)
        self.client.force_login(membro("portao@expressar.test", Perfil.PORTARIA))
        self.assertEqual(self.client.get(self.url()).status_code, 403)

    def test_cortesia_de_outro_evento_nao_e_alvo(self):
        self.emitir()
        outro = self.evento("Recital de inverno")
        c = self.cupom()
        c.eventos.set([outro])
        r = self.client.post(self.url(), {"acao": f"pausar-{c.pk}"})
        self.assertEqual(r.status_code, 404)
        self.assertEqual(Pedido.objects.count(), 0)
