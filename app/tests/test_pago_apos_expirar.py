"""Pix pago depois do prazo: refaz a reserva e conclui a venda; sem lugar, devolve o valor e avisa."""
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from eventos.models import EventoLocal, Sessao
from financeiro.models import Reembolso
from pagamentos.models import Cobranca
from pagamentos.servicos import expirar_pedido, processar_aviso, resolver_pendentes
from pedidos.models import Carrinho, Ingresso, Pedido
from tests.test_compra import Comprador


class PagoDepoisDoPrazo(Comprador):
    def expirado_com_pix(self):
        pedido = self.ate_pagamento(1, 0)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        Pedido.objects.filter(pk=pedido.pk).update(pagamento_expira_em=timezone.now())
        self.assertTrue(expirar_pedido(pedido.pk, timezone.now()))
        self.assertEqual(self.ocupados(), 0)  # o lugar voltou à venda
        return pedido, Cobranca.objects.get(pedido=pedido)

    def pagar(self, cobranca, chave="ev-tarde"):
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            r = processar_aviso(chave, cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        self.assertEqual(r, "apos_expirar")

    def test_com_lugar_conclui_a_venda_e_reserva_de_novo(self):
        pedido, cobranca = self.expirado_com_pix()
        self.pagar(cobranca)
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.CONFIRMADO)
        self.assertEqual(self.ocupados(), 1)
        self.assertEqual(Cobranca.objects.get(pk=cobranca.pk).situacao, "paga")
        self.assertEqual(Ingresso.objects.filter(item__pedido=pedido).count(), 1)
        self.assertFalse(Reembolso.objects.filter(pedido=pedido).exists())

    def test_sem_lugar_devolve_o_valor_e_avisa(self):
        pedido, cobranca = self.expirado_com_pix()
        el = EventoLocal.objects.get(pk=self.sessao.evento_local_id)
        Sessao.objects.filter(pk=self.sessao.pk).update(ocupados=el.capacidade)  # alguém comprou o último lugar
        self.pagar(cobranca)
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.REEMBOLSADO)
        self.assertEqual(self.ocupados(), el.capacidade)  # nada passou da capacidade
        self.assertFalse(Ingresso.objects.filter(item__pedido=pedido).exists())
        r = Reembolso.objects.get(pedido=pedido)
        self.assertEqual((r.origem, r.valor), (Reembolso.Origem.PAGO_APOS_EXPIRAR, cobranca.valor_cobrado))
        self.assertIn(r.situacao, [Reembolso.Situacao.EM_PROCESSAMENTO, Reembolso.Situacao.CONCLUIDO])
        # O "não deu certo" é um alerta na tela do pedido, não um e-mail.
        self.assertFalse([m for m in mail.outbox if "Não foi possível" in m.subject])
        for url in (reverse("pedidos:pedido", args=[pedido.numero]), reverse("pedidos:pagamento", args=[pedido.numero])):
            tela = self.client.get(url)
            self.assertContains(tela, 'role="alertdialog"')  # popup com OK
            self.assertContains(tela, "Ingressos indisponíveis")
            self.assertContains(tela, "O pagamento foi recebido após o término da reserva e a sessão está esgotada.")
            self.assertContains(tela, "devolvidos via Pix")
            self.assertContains(tela, "Ver outros eventos</button>")
            self.assertContains(tela, 'aria-label="Fechar"')

    def test_varredura_resolve_o_que_ficou_para_tras_uma_vez_so(self):
        pedido, cobranca = self.expirado_com_pix()
        processar_aviso("ev-sem-worker", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())  # sem on_commit
        self.assertEqual(Pedido.objects.get(pk=pedido.pk).situacao, Pedido.Situacao.PAGO_APOS_EXPIRAR)
        self.assertContains(self.client.get(reverse("pedidos:pedido", args=[pedido.numero])), "Estamos conferindo se ainda há lugares")
        self.assertEqual(resolver_pendentes(), 1)
        self.assertEqual(resolver_pendentes(), 0)
        self.assertEqual(Pedido.objects.get(pk=pedido.pk).situacao, Pedido.Situacao.CONFIRMADO)
        self.assertEqual(self.ocupados(), 1)

    def test_sem_nenhum_lugar_o_ok_leva_aos_eventos(self):
        pedido, cobranca = self.expirado_com_pix()
        el = EventoLocal.objects.get(pk=self.sessao.evento_local_id)
        Sessao.objects.filter(pk=self.sessao.pk).update(ocupados=el.capacidade)
        self.pagar(cobranca)
        tela = self.client.get(reverse("pedidos:pedido", args=[pedido.numero]))
        self.assertContains(tela, '<form method="get" action="/"><button class="botao" autofocus>Ver outros eventos</button></form>')
        self.assertNotContains(tela, 'value="refazer"')
        resposta = self.client.post(reverse("pedidos:pedido", args=[pedido.numero]), {"acao": "refazer"})
        self.assertRedirects(resposta, reverse("inicio"), fetch_redirect_response=False)
        self.assertFalse(Carrinho.objects.filter(usuario=self.u, itens__isnull=False).exists())

    def test_so_volta_ao_carrinho_o_que_tem_lugar_hoje(self):
        """Pedido de 3 pago depois do prazo, só 2 lugares agora: o pedido é devolvido e 2 voltam ao carrinho."""
        pedido = self.ate_pagamento(3, 0)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        Pedido.objects.filter(pk=pedido.pk).update(pagamento_expira_em=timezone.now())
        expirar_pedido(pedido.pk, timezone.now())
        el = EventoLocal.objects.get(pk=self.sessao.evento_local_id)
        Sessao.objects.filter(pk=self.sessao.pk).update(ocupados=el.capacidade - 2)
        self.pagar(Cobranca.objects.get(pedido=pedido))
        self.assertEqual(Pedido.objects.get(pk=pedido.pk).situacao, Pedido.Situacao.REEMBOLSADO)
        tela = self.client.get(reverse("pedidos:pedido", args=[pedido.numero]))
        self.assertContains(tela, "Ainda estão disponíveis <strong>2 dos 3</strong> ingressos solicitados.")
        self.assertContains(tela, "Não foi possível concluir sua compra")
        self.assertContains(tela, 'value="refazer" autofocus>Ir ao carrinho com 2 ingressos</button>')
        resposta = self.client.post(reverse("pedidos:pedido", args=[pedido.numero]), {"acao": "refazer"}, follow=True)
        self.assertRedirects(resposta, reverse("pedidos:carrinho"))
        self.assertContains(resposta, "Subtotal deste evento")
        self.assertEqual(Carrinho.objects.get(usuario=self.u).itens.count(), 2)
        self.assertContains(resposta, "2 de 3 ingressos voltaram ao carrinho")
        self.client.post(reverse("pedidos:pedido", args=[pedido.numero]), {"acao": "refazer"})  # OK de novo não duplica
        self.assertEqual(Carrinho.objects.get(usuario=self.u).itens.count(), 2)
