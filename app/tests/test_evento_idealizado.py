"""Evento só idealizado na venda dos kits e avisos aos titulares (HU-010, 012, 015, 143, 164, 181; EP14).

O kit financia a produção: o evento é publicado só com o nome, vende os kits, e
data, local e capacidade entram depois, dimensionados pelos usos de cupons.
"""
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from unittest import mock

from django.core import mail
from django.urls import reverse

from comunicacao import avisos
from comunicacao.models import EnvioEmail
from contas.models import Usuario
from cupons.models import Cupom
from eventos import imagens, publicacao
from eventos import servicos as ev
from eventos.models import Evento
from eventos.servicos import SessaoInformada
from ingressos import servicos as ing
from kits.models import ItemKit, Kit
from pedidos.models import ItemPedido, Pedido
from tests.test_eventos import AGORA, SP, Base
from tests.test_publicacao import foto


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
        self.assertIn("20/03/2027 19:00 · UNIFEMM", mail.outbox[0].body)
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
        # Sem data e local, o evento não tem página: o link leva à venda dos kits (usuário, 30/12/2026).
        self.assertRedirects(self.client.get(reverse("pagina_evento", args=[self.e.slug])),
                             reverse("pagina_kits", args=[self.e.slug]))
        pagina = self.client.get(reverse("pagina_kits", args=[self.e.slug]))
        self.assertContains(pagina, "Data e local a definir")
        self.assertContains(pagina, "A data e o local serão anunciados depois da venda dos kits.")
        self.assertContains(self.client.get(reverse("eventos:lista")), "Data e local a definir")
        self.assertContains(self.client.get(reverse("eventos:revisar", args=[self.e.pk])), "Data e local a definir")
        vitrine = self.client.get("/").content.decode()
        # Kits primeiro (a venda que vem antes), depois os eventos com data; o idealizado só tem o cartão do kit.
        self.assertLess(vitrine.index("Festival Expressar 2027"), vitrine.index("Recital de inverno"))
        self.assertIn("Data e local a definir", vitrine)
        self.assertNotIn(f'href="{reverse("pagina_evento", args=[self.e.slug])}"', vitrine)


class AvisoVendaDeIngressosAberta(ComEventoIdealizado):
    """HU-164/HU-181: na 1ª abertura da venda de ingressos, cada titular com usos recebe os códigos e o link."""

    def setUp(self):
        super().setUp()
        ItemKit.objects.filter(pk=self.item.pk).update(tipo_desconto="percentual", valor_desconto=Decimal("50"))
        self.sessoes()
        dados = {**ing.formulario_do_modelo(self.e, "gratuito"), "nome": "Entrada"}
        ing.salvar(self.e, ing.validar(self.e, dados))
        imagens.enviar(self.e, [foto()])
        self.assertEqual(publicacao.publicar(self.e, self.adm, AGORA), [])
        self.e.refresh_from_db()
        self.bia = self.titular("bia@exemplo.test", usos=4, usados=1)
        self.titular("caio@exemplo.test", usos=4, usados=4)  # sem usos: não recebe

    def configurar(self, **mudancas):
        cfg = publicacao.validar(self.e, {**publicacao.formulario(self.e), **mudancas}, AGORA)
        self.assertEqual(cfg.erros, {})
        with self.captureOnCommitCallbacks(execute=True):
            publicacao.salvar(self.e, cfg, self.adm, AGORA)

    def test_abrir_pelo_botao_avisa_uma_vez_quem_tem_usos(self):
        self.configurar(ingressos_escolha="abrir")
        self.assertEqual([m.to for m in mail.outbox], [["bia@exemplo.test"]])
        email = mail.outbox[0]
        self.assertEqual(email.subject, "Festival Expressar 2027: a venda de ingressos abriu")
        self.assertIn(f"- {self.bia.codigo}: 3 uso(s) restante(s)", email.body)
        self.assertIn(f"/e/{self.e.slug}/?cupom={self.bia.codigo}", email.body)
        self.assertIsNotNone(publicacao.janela(self.e, "ingressos").primeira_abertura_em)
        self.configurar(ingressos_escolha="fechada")
        self.configurar(ingressos_escolha="abrir")
        self.assertEqual(len(mail.outbox), 1)

    def test_abrir_por_data_avisa_pela_varredura(self):
        self.configurar(ingressos_escolha="por_data", ingressos_inicio="2026-12-10T10:00", ingressos_fim="")
        self.assertEqual(mail.outbox, [])
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(publicacao.abrir_vendas_agendadas(datetime(2026, 12, 9, 10, 0, tzinfo=SP)), [])
            self.assertEqual(publicacao.abrir_vendas_agendadas(datetime(2026, 12, 10, 10, 1, tzinfo=SP)), [self.e.pk])
            self.assertEqual(publicacao.abrir_vendas_agendadas(datetime(2026, 12, 10, 10, 2, tzinfo=SP)), [])
        self.assertEqual([m.to for m in mail.outbox], [["bia@exemplo.test"]])

    def test_link_do_email_preenche_o_cupom_no_carrinho(self):
        r = self.client.get(reverse("pagina_evento", args=[self.e.slug]) + f"?cupom={self.bia.codigo}")
        self.assertContains(r, f"Cupom <strong>{self.bia.codigo}</strong>: fica preenchido no carrinho")
        self.assertEqual(self.client.session["codigo_cupom"], self.bia.codigo)


class RetomadaDosAvisos(ComEventoIdealizado):
    """Envio que falha fica registrado e a varredura do beat tenta de novo, até 5 vezes."""

    def setUp(self):
        super().setUp()
        self.titular("bia@exemplo.test")
        publicacao.publicar(self.e, self.adm, AGORA)
        self.e.refresh_from_db()

    def test_falha_e_retomada(self):
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("SMTP fora do ar")):
            with self.captureOnCommitCallbacks(execute=True):
                self.sessoes()
        envio = EnvioEmail.objects.get()
        self.assertEqual((envio.situacao, envio.tentativas, envio.erro), ("falhou", 1, "OSError: SMTP fora do ar"))
        self.assertEqual(avisos.retomar(), 1)
        envio.refresh_from_db()
        self.assertEqual((envio.situacao, envio.tentativas, envio.erro), ("enviado", 2, ""))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(avisos.retomar(), 0)

    def test_para_depois_de_5_tentativas(self):
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("SMTP fora do ar")):
            with self.captureOnCommitCallbacks(execute=True):
                self.sessoes()
            for _ in range(6):
                avisos.retomar()
        self.assertEqual(EnvioEmail.objects.get().tentativas, avisos.MAX_TENTATIVAS)

    def test_pendente_parado_e_retomado(self):
        with mock.patch("comunicacao.avisos.transaction.on_commit"):  # worker caiu antes de mandar
            self.sessoes()
        modelo = avisos._modelo(avisos.DATA_LOCAL)
        envio = EnvioEmail.objects.create(
            modelo=modelo, destinatario_email="bia@exemplo.test", usuario=Usuario.objects.get(email="bia@exemplo.test"),
            evento=self.e, assunto="x", chave_idempotencia=f"data_local_definidos:evento:{self.e.pk}:usuario:0")
        self.assertEqual(avisos.retomar(), 0)  # pendente há menos de 2 minutos
        EnvioEmail.objects.filter(pk=envio.pk).update(criado_em=AGORA - timedelta(minutes=5))
        self.assertEqual(avisos.retomar(), 1)
        self.assertIn("data e local definidos", mail.outbox[0].subject)
