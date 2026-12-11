"""Evento só idealizado na venda dos kits (HU-010, 012, 015, 143, 181; EP14).

O kit financia a produção: o evento é publicado só com o nome, vende os kits, e
data, local e capacidade entram depois, dimensionados pelos usos de cupons.
"""
from datetime import date, time
from decimal import Decimal

from django.core import mail
from django.urls import reverse

from comunicacao import avisos
from comunicacao.models import EnvioEmail
from contas.models import Usuario
from cupons.models import Cupom
from eventos import publicacao
from eventos import servicos as ev
from eventos.models import Evento
from eventos.servicos import SessaoInformada
from kits.models import ItemKit, Kit
from pedidos.models import ItemPedido, Pedido
from tests.test_eventos import AGORA, Base


class ComEventoIdealizado(Base):
    def setUp(self):
        self.e = self.evento("Festival Expressar 2027")
        self.kit = Kit.objects.create(evento=self.e, nome="Kit Família", preco=Decimal("300.00"),
                                      quantidade_disponivel=80, prefixo_codigo="EXPR27")
        self.item = ItemKit.objects.create(kit=self.kit, usos=4, tipo_desconto="a_definir")
        self.numero = 48000

    def titular(self, email, usos=4, usados=0, situacao=Cupom.Situacao.ATIVO):
        usuario = Usuario.objects.filter(email=email).first() or Usuario.objects.create_user(
            email, "senha-forte-123", nome=email.split("@")[0].title())
        self.numero += 1
        pedido = Pedido.objects.create(numero=self.numero, tipo=Pedido.Tipo.KITS, comprador=usuario,
                                       reserva_expira_em=AGORA)
        venda = ItemPedido.objects.create(pedido=pedido, tipo=ItemPedido.Tipo.KIT, kit=self.kit,
                                          preco_unitario=Decimal("300.00"), valor_final=Decimal("300.00"))
        cupom = Cupom.objects.create(
            codigo=f"EXPR27-{self.numero}", origem=Cupom.Origem.KIT, tipo_desconto="a_definir", vale_para="so_inteira",
            limite_usos=usos, usos_feitos=usados, situacao=situacao, kit_vendido=venda, item_kit=self.item, titular=usuario,
        )
        cupom.eventos.add(self.e)
        return cupom

    def sessoes(self, evento=None):
        r = ev.salvar_data_e_local(evento or self.e, [SessaoInformada(date(2027, 3, 20), time(19, 0), self.unifemm.pk)],
                                   {self.unifemm.pk: 520}, AGORA)
        assert r.ok, r.erros
        return r


class UsosDeCuponsDisponiveis(ComEventoIdealizado):
    def test_soma_o_que_resta_nos_cupons_de_kit_ativos(self):
        self.titular("bia@exemplo.test", usos=4, usados=1)
        self.titular("caio@exemplo.test", usos=4)
        self.titular("davi@exemplo.test", usos=4, situacao=Cupom.Situacao.CANCELADO)
        self.assertEqual(avisos.usos_de_cupons_disponiveis(self.e), 7)

    def test_sem_kit_vendido_e_zero(self):
        self.assertEqual(avisos.usos_de_cupons_disponiveis(self.e), 0)


class AvisoDataELocalDefinidos(ComEventoIdealizado):
    def test_primeira_sessao_com_evento_publicado_avisa_cada_titular_uma_vez(self):
        self.titular("bia@exemplo.test")
        self.titular("bia@exemplo.test")  # dois kits, um e-mail
        self.titular("caio@exemplo.test")
        self.assertEqual(publicacao.publicar(self.e, self.adm, AGORA), [])
        self.e.refresh_from_db()
        with self.captureOnCommitCallbacks(execute=True):
            r = self.sessoes()
        self.e.refresh_from_db()
        self.assertEqual(self.e.data_local_definidos_em, AGORA)
        self.assertIn(("Data e local definidos: os titulares de kit recebem um e-mail com a novidade", False), r.avisos)
        self.assertEqual(sorted(m.to[0] for m in mail.outbox), ["bia@exemplo.test", "caio@exemplo.test"])
        self.assertEqual(mail.outbox[0].subject, "Festival Expressar 2027: data e local definidos")
        self.assertIn("20/03/2027 às 19:00 · UNIFEMM", mail.outbox[0].body)
        self.assertEqual(EnvioEmail.objects.filter(situacao=EnvioEmail.Situacao.ENVIADO).count(), 2)

        with self.captureOnCommitCallbacks(execute=True):
            self.sessoes()
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(avisos.avisar_data_local_definidos(self.e.pk), 0)

    def test_rascunho_nao_avisa(self):
        self.titular("bia@exemplo.test")
        with self.captureOnCommitCallbacks(execute=True):
            self.sessoes()
        self.e.refresh_from_db()
        self.assertIsNone(self.e.data_local_definidos_em)
        self.assertEqual(mail.outbox, [])


class TelasDoEventoIdealizado(ComEventoIdealizado):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.adm)
        self.url = reverse("eventos:data_e_local", args=[self.e.pk])

    def test_definir_depois_segue_para_ingresso(self):
        self.titular("bia@exemplo.test")
        tela = self.client.get(self.url)
        self.assertContains(tela, "Ainda sem data e local?")
        self.assertContains(tela, 'value="definir-depois"')
        self.assertContains(tela, "Usos de cupons disponíveis: <strong>4</strong>")
        r = self.client.post(self.url, {"acao": "definir-depois", "n_sessoes": "1"}, follow=True)
        self.assertRedirects(r, reverse("eventos:ingresso", args=[self.e.pk]))
        self.assertContains(r, "a venda de ingressos só abre depois de informar data, local e capacidade.")
        self.e.refresh_from_db()
        self.assertEqual(self.e.etapa_assistente, 3)
        self.assertContains(self.client.get(self.url), "Data e local a definir.")

    def test_usos_comparados_com_a_capacidade_das_sessoes(self):
        self.titular("bia@exemplo.test")
        self.titular("caio@exemplo.test", usos=None)
        self.sessoes()
        tela = self.client.get(self.url)
        self.assertContains(tela, "Usos de cupons disponíveis: <strong>4</strong> · 1 cupom(ns) de kit sem limite de usos"
                                  " · capacidade total das sessões: <strong>520</strong>")

    def test_definir_depois_some_com_sessao_cadastrada(self):
        self.sessoes()
        self.assertNotContains(self.client.get(self.url), 'value="definir-depois"')
        self.client.post(self.url, {"acao": "definir-depois", "n_sessoes": "0"})
        self.assertTrue(publicacao.tem_data_e_local(self.e))

    def test_pagina_lista_revisao_e_vitrine_mostram_data_e_local_a_definir(self):
        publicacao.publicar(self.e, self.adm, AGORA)
        self.e.refresh_from_db()
        com_data = self.evento("Recital de inverno")
        self.sessoes(com_data)
        Evento.objects.filter(pk=com_data.pk).update(status=Evento.Status.PUBLICADO, publicado_em=AGORA)
        pagina = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        self.assertContains(pagina, "Data e local a definir")
        self.assertContains(pagina, "A data e o local serão anunciados depois da venda dos kits.")
        self.assertContains(self.client.get(reverse("eventos:lista")), "Data e local a definir")
        self.assertContains(self.client.get(reverse("eventos:revisar", args=[self.e.pk])), "Data e local a definir")
        vitrine = self.client.get("/").content.decode()
        self.assertLess(vitrine.index("Recital de inverno"), vitrine.index("Festival Expressar 2027"))
        self.assertIn("Data e local a definir", vitrine)
