"""Painel do evento (E01, HU-100): indicadores, vendas por dia, ocupação, vendas por ingresso e abrir/fechar vendas."""
from datetime import timedelta
from decimal import Decimal
from itertools import count

from django.urls import reverse
from django.utils import timezone

from cupons.models import Cupom
from eventos import painel
from eventos.models import Evento, JanelaVenda
from financeiro.models import ItemReembolso, Reembolso
from pedidos.models import Ingresso, ItemPedido, Pedido
from portaria.models import Entrada, Leitor
from privacidade.models import RegistroAuditoria
from tests.test_compra import Comprador

NUMEROS = count(90000)


class ComVendas(Comprador):
    def pedido(self, inteiras=2, meias=0, situacao=Pedido.Situacao.CONFIRMADO, quando=None, desconto=Decimal("0")):
        quando = quando or timezone.now()
        u = getattr(self, "u", None) or self.comprador()
        self.u = u
        itens = [(self.inteira, Decimal("80"))] * inteiras + [(self.meia, Decimal("40"))] * meias
        subtotal = sum(p for _, p in itens)
        p = Pedido.objects.create(
            numero=next(NUMEROS), tipo=Pedido.Tipo.INGRESSOS, comprador=u, situacao=situacao,
            reserva_expira_em=quando + timedelta(minutes=5), subtotal=subtotal, desconto=desconto * len(itens),
            total=subtotal - desconto * len(itens),
            confirmado_em=quando if situacao in painel.JA_PAGOS else None,
        )
        for entrada, preco in itens:
            ItemPedido.objects.create(pedido=p, tipo=ItemPedido.Tipo.INGRESSO, sessao=self.sessao, tipo_ingresso=self.tipo,
                                      tipo_entrada=entrada, preco_unitario=preco, desconto=desconto, valor_final=preco - desconto)
        return p

    def abrir(self, **params):
        self.client.force_login(self.adm)
        return self.client.get(reverse("eventos:painel", args=[self.e.pk]), params)


class Indicadores(ComVendas):
    def test_vendidos_valor_pago_aguardando_e_reembolso(self):
        self.pedido(2, 1)
        self.pedido(1, quando=timezone.now() - timedelta(days=3))
        self.pedido(3, situacao=Pedido.Situacao.AGUARDANDO_PAGAMENTO)
        self.pedido(1, situacao=Pedido.Situacao.EXPIRADO)
        reembolsado = self.pedido(1, situacao=Pedido.Situacao.REEMBOLSADO)
        item = reembolsado.itens.get()
        ItemPedido.objects.filter(pk=item.pk).update(situacao=ItemPedido.Situacao.REEMBOLSADO)
        r = Reembolso.objects.create(pedido=reembolsado, origem=Reembolso.Origem.COMPRADOR, situacao=Reembolso.Situacao.CONCLUIDO,
                                     valor=Decimal("80"))
        ItemReembolso.objects.create(reembolso=r, item=item, valor=Decimal("80"))

        ind = painel.indicadores(self.e, [self.sessao], True, timezone.now())
        self.assertEqual((ind["vendidos"], ind["capacidade"], ind["vendidos_hoje"]), (4, 520, 3))
        # 80+80+40 + 80 + 80 (reembolsado) − 80 devolvido.
        self.assertEqual(ind["valor_pago"], "R$ 280,00")
        self.assertEqual(ind["devolvido"], "R$ 80,00")
        self.assertEqual(ind["aguardando"], 1)

    def test_cortesias_kits_e_check_ins(self):
        cortesia = Cupom.objects.create(codigo="CORT-1", origem=Cupom.Origem.CORTESIA, tipo_desconto="gratuito", limite_usos=1,
                                        usos_feitos=1, destinatario_nome="Ana", destinatario_email="a@exemplo.test",
                                        enviado_em=timezone.now())
        cortesia.eventos.add(self.e)
        outra = Cupom.objects.create(codigo="CORT-2", origem=Cupom.Origem.CORTESIA, tipo_desconto="gratuito", limite_usos=1,
                                     destinatario_nome="Bia", destinatario_email="b@exemplo.test")
        outra.eventos.add(self.e)
        p = self.pedido(1)
        item = p.itens.get()
        ingresso = Ingresso.objects.create(item=item, sessao=self.sessao, codigo_curto="ABC123", qr_token="t-1",
                                           participante_nome="Maria", participante_email="m@exemplo.test",
                                           situacao=Ingresso.Situacao.USADO)
        leitor = Leitor.objects.create(evento=self.e, nome="Portão 1", identificador_aparelho="cel-1")
        Entrada.objects.create(ingresso=ingresso, sessao=self.sessao, leitor=leitor, operador=self.adm, origem="qr",
                               chave_leitura="k-1")

        ind = painel.indicadores(self.e, [self.sessao], True, timezone.now())
        self.assertEqual(ind["cortesias"], {"emitidas": 2, "usadas": 1, "enviadas": 1})
        self.assertEqual((ind["entradas"], ind["entradas_hoje"]), (1, 1))
        self.assertIsNone(ind["kit"])

    def test_vendas_por_dia_ocupacao_e_por_ingresso(self):
        self.pedido(2, 1)
        self.pedido(1, quando=timezone.now() - timedelta(days=2), desconto=Decimal("16"))
        self.pedido(5, quando=timezone.now() - timedelta(days=20))
        g = painel.vendas_por_dia(self.e, [self.sessao], timezone.now())
        self.assertEqual(len(g["dias"]), 14)
        self.assertEqual([d["n"] for d in g["dias"]][-3:], [1, 0, 3])
        self.assertEqual((g["total"], g["dias"][-1]["altura"], g["dias"][-1]["hoje"]), (4, 100, True))

        oc = painel.ocupacao([self.sessao])[0]
        self.assertEqual((oc["vendidos"], oc["capacidade"]), (9, 520))

        linhas = {(li["tipo_entrada__nome"], li["n"], li["cupom"], li["valor"]) for li in painel.por_ingresso([self.sessao])}
        # 7 inteiras a R$ 80 + 1 com R$ 16 de cupom = R$ 624; 1 meia a R$ 40.
        self.assertEqual(linhas, {("Inteira", 8, 1, "R$ 624,00"), ("Meia-entrada estudante", 1, 0, "R$ 40,00")})


class Tela(ComVendas):
    def test_lista_leva_ao_painel_e_rascunho_volta_ao_assistente(self):
        self.client.force_login(self.adm)
        r = self.client.get(reverse("eventos:lista"))
        self.assertContains(r, reverse("eventos:painel", args=[self.e.pk]))
        self.assertContains(r, "Painel do evento")
        rascunho = self.evento("Recital de inverno")
        r = self.client.get(reverse("eventos:painel", args=[rascunho.pk]))
        self.assertRedirects(r, reverse("eventos:revisar", args=[rascunho.pk]))

    def test_painel_mostra_indicadores_grafico_e_atualizacao(self):
        self.pedido(2, 1)
        r = self.abrir()
        self.assertContains(r, "Ingressos vendidos")
        self.assertContains(r, "3 / 520")
        self.assertContains(r, "R$ 200,00")
        self.assertContains(r, "Vendas por dia")
        self.assertContains(r, "Ocupação por sessão")
        self.assertContains(r, 'data-atualizar="60"')
        self.assertContains(r, "painel_evento.js")
        self.assertContains(r, "Fechar venda de ingressos")

    def test_fechar_e_abrir_venda_com_auditoria(self):
        self.client.force_login(self.adm)
        url = reverse("eventos:painel", args=[self.e.pk])
        r = self.client.post(url, {"acao": "fechar-ingressos"}, follow=True)
        self.assertContains(r, "Venda de ingressos fechada.")
        j = JanelaVenda.objects.get(evento=self.e, tipo="ingressos")
        self.assertEqual(j.estado_manual, JanelaVenda.Manual.FECHADA)
        self.assertTrue(RegistroAuditoria.objects.filter(evento=self.e, acao="venda.fechar").exists())
        self.assertContains(r, "Abrir venda de ingressos")

        self.client.post(url, {"acao": "abrir-ingressos"})
        j.refresh_from_db()
        self.assertEqual(j.estado_manual, JanelaVenda.Manual.ABERTA)

    def test_kits_sem_kit_nao_abrem(self):
        self.client.force_login(self.adm)
        r = self.client.post(reverse("eventos:painel", args=[self.e.pk]), {"acao": "abrir-kits"}, follow=True)
        self.assertContains(r, "Venda de kits não abriu: nenhum kit cadastrado.")
        self.assertFalse(JanelaVenda.objects.filter(evento=self.e, tipo="kits", estado_manual="aberta").exists())

    def test_filtro_por_sessao(self):
        from datetime import time

        from eventos import servicos as ev
        from eventos.models import Sessao
        from eventos.servicos import SessaoInformada
        from tests.test_eventos import SP

        dia = (timezone.now() + timedelta(days=61)).astimezone(SP).date()
        atual = SessaoInformada(self.sessao.inicio.astimezone(SP).date(), time(16, 30), self.unifemm.pk, id=self.sessao.pk)
        r = ev.salvar_data_e_local(self.e, [atual, SessaoInformada(dia, time(16, 30), self.unifemm.pk)], {self.unifemm.pk: 520},
                                   timezone.now())
        assert r.ok, r.erros
        segunda = Sessao.objects.exclude(pk=self.sessao.pk).get(evento_local__evento=self.e)
        self.pedido(2)
        r = self.abrir()
        self.assertContains(r, "Todas · 2/1040")
        r = self.abrir(sessao=segunda.pk)
        self.assertContains(r, "0 / 520")
        self.assertEqual(r.context["escolhida"], segunda)
        self.assertEqual(self.e.status, Evento.Status.PUBLICADO)
