"""Vitrine de kits, compra e Meus kits — K04 (HU-163, HU-164, HU-197)."""
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core import mail
from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from cupons.models import Cupom
from eventos.models import JanelaVenda
from kits.models import Kit
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos.models import Pedido
from tests.test_compra import SENHA
from tests.test_kits_tela import ComKits


class ComKitAVenda(ComKits):
    def setUp(self):
        super().setUp()
        self.fechar_ingressos()
        _, self.kit = self.criar()
        JanelaVenda.objects.update_or_create(evento=self.e, tipo=JanelaVenda.Tipo.KITS,
                                             defaults={"estado_manual": JanelaVenda.Manual.ABERTA})
        self.client.logout()
        self.maria = self.comprador()

    def comprar_url(self):
        return reverse("pedidos:kit_comprar", args=[self.e.slug, self.kit.pk])

    def reservar(self, quantidade=1):
        self.client.login(username=self.maria.email, password=SENHA)
        self.client.post(self.comprar_url(), {"quantidade": quantidade, "aceite": "1", "acao": "continuar"})
        return Pedido.objects.filter(tipo=Pedido.Tipo.KITS).order_by("-pk").first()


class PaginaDosKits(ComKitAVenda):
    """O kit é uma venda e o ingresso é outra: a venda de kits fica em /VendaKit, independente do evento
    (usuário, 30/12/2026)."""

    def test_secao_kits_e_pacotes(self):
        self.assertEqual(reverse("venda_kits"), "/VendaKit/")
        r = self.client.get(reverse("venda_kits"))
        self.assertContains(r, f'id="kits-{self.e.slug}"')
        self.assertContains(r, self.e.nome)
        self.assertContains(r, "Venda de kits")
        self.assertContains(r, "Kit Família")
        self.assertContains(r, "R$ 250,00")
        self.assertContains(r, "2 cupons: 100% para 5 ingressos + 20% para 10 ingressos")
        self.assertContains(r, "O kit não reserva lugar:")
        self.assertContains(r, "Restam 40 kits")
        self.assertContains(r, "Até R$ 560,00 em descontos nos ingressos")
        self.assertNotContains(r, "Economize")
        self.assertContains(r, self.comprar_url())
        self.assertContains(r, "data-carrossel-imagens", count=0)  # cenário com 1 imagem: sem controles
        self.assertNotContains(r, "ingressos-titulo")  # sem sessões nem quadro de ingressos

    def test_enderecos_antigos_levam_ao_vendakit(self):
        self.assertRedirects(self.client.get(reverse("pagina_kits", args=[self.e.slug])),
                             f"/VendaKit/#kits-{self.e.slug}", fetch_redirect_response=False)
        self.assertRedirects(self.client.get("/vendakit/"), "/VendaKit/", status_code=301)
        Kit.objects.filter(pk=self.kit.pk).update(pausado=True)
        self.assertEqual(self.client.get(reverse("pagina_kits", args=[self.e.slug])).status_code, 404)

    def test_evento_so_por_link_entra_pelo_link(self):
        from eventos.models import Evento
        Evento.objects.filter(pk=self.e.pk).update(visibilidade=Evento.Visibilidade.PRIVADO)
        self.assertNotContains(self.client.get("/VendaKit/"), f'id="kits-{self.e.slug}"')
        self.assertRedirects(self.client.get(reverse("pagina_kits", args=[self.e.slug])),
                             f"/VendaKit/?evento={self.e.slug}#kits-{self.e.slug}", fetch_redirect_response=False)
        self.assertContains(self.client.get(f"/VendaKit/?evento={self.e.slug}"), f'id="kits-{self.e.slug}"')

    def test_pagina_do_evento_nao_mostra_kits(self):
        r = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "Kits e pacotes")
        self.assertNotContains(r, "Kit Família")
        self.assertNotContains(r, self.comprar_url())
        self.assertNotContains(r, "Kits à venda")
        self.assertNotContains(r, reverse("pagina_kits", args=[self.e.slug]))
        self.assertNotContains(r, "/VendaKit/#kits-")

    def test_duas_vitrines_independentes(self):
        """Usuário, 30/12/2026: "São 2 vitrines independentes: Kits e Eventos (Ingressos)"."""
        vitrine = self.client.get("/").content.decode()
        self.assertIn(f'href="{reverse("pagina_evento", args=[self.e.slug])}"', vitrine)
        self.assertNotIn("#kits-", vitrine)
        self.assertNotIn("Ver kits", vitrine)
        self.assertIn('href="/VendaKit/">', vitrine)  # o topo leva à vitrine de kits
        kits = self.client.get("/VendaKit/").content.decode()
        self.assertIn(f'id="kits-{self.e.slug}"', kits)
        self.assertIn('aria-current="page" href="/VendaKit/"', kits)

    def test_esgotado_e_pausado(self):
        Kit.objects.filter(pk=self.kit.pk).update(ocupados=40)
        r = self.client.get(reverse("venda_kits"))
        self.assertContains(r, "Esgotado")
        self.assertNotContains(r, self.comprar_url())
        Kit.objects.filter(pk=self.kit.pk).update(pausado=True)
        r = self.client.get(reverse("venda_kits"))
        self.assertNotContains(r, f'id="kits-{self.e.slug}"')
        self.assertContains(r, "Nenhum kit à venda agora.")

    def test_venda_de_kits_fechada(self):
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.KITS).update(estado_manual=JanelaVenda.Manual.FECHADA)
        r = self.client.get(reverse("venda_kits"))
        self.assertContains(r, "Venda de kits do evento fechada")
        self.assertNotContains(r, self.comprar_url())


class Comprar(ComKitAVenda):
    def test_visitante_vai_para_o_login_e_volta_ao_kit(self):
        r = self.client.get(self.comprar_url())
        self.assertRedirects(r, f"{reverse('login')}?next={self.comprar_url().replace('/', '%2F')}&motivo=kit",
                             fetch_redirect_response=False)
        r = self.client.post(f"{reverse('login')}?next={self.comprar_url()}", {"username": self.maria.email, "password": SENHA})
        self.assertRedirects(r, self.comprar_url())

    def test_tela_com_resumo_e_aceite(self):
        self.client.force_login(self.maria)
        r = self.client.get(self.comprar_url())
        self.assertContains(r, "Comprar Kit Família")
        self.assertContains(r, "Você recebe cupons, não ingressos.")
        self.assertNotContains(r, "← Venda de kits")  # chevron-left e ícones minus/plus do padrão (30/12/2026)
        self.assertContains(r, 'aria-label="Menos um kit"')
        self.assertContains(r, "Li e aceito as regras do kit:")
        self.assertContains(r, "CPF ***.***.")
        r = self.client.post(self.comprar_url(), {"quantidade": "1", "acao": "mais"})
        self.assertContains(r, "Você recebe 4 cupons (2 por kit)")
        self.assertContains(r, "R$ 500,00")

    def test_sem_aceite_nao_reserva(self):
        self.client.force_login(self.maria)
        r = self.client.post(self.comprar_url(), {"quantidade": "1", "acao": "continuar"})
        self.assertContains(r, "Marque o aceite das regras do kit para pagar.")
        self.assertFalse(Pedido.objects.filter(tipo=Pedido.Tipo.KITS).exists())

    def test_email_nao_confirmado(self):
        u = self.comprador("joao@exemplo.test", confirmado=False, cpf=None)
        self.client.force_login(u)
        r = self.client.post(self.comprar_url(), {"quantidade": "1", "aceite": "1", "acao": "continuar"})
        self.assertContains(r, "Confirme seu e-mail para continuar.")

    def test_quantidade_acima_do_estoque(self):
        Kit.objects.filter(pk=self.kit.pk).update(ocupados=39)
        self.client.force_login(self.maria)
        r = self.client.post(self.comprar_url(), {"quantidade": "2", "aceite": "1", "acao": "continuar"})
        self.assertContains(r, "Até 1 kit neste pedido.")

    def test_reserva_separa_o_estoque_e_vai_ao_pix(self):
        pedido = self.reservar(2)
        self.assertEqual((pedido.situacao, pedido.total, pedido.itens.count()), ("reservado", Decimal("500.00"), 2))
        self.assertIsNotNone(pedido.regras_kit_aceitas_em)
        self.kit.refresh_from_db()
        self.assertEqual(self.kit.ocupados, 2)
        r = self.client.get(reverse("pedidos:kit_pedido", args=[pedido.numero]))
        self.assertContains(r, "Pagamento do kit")
        self.assertContains(r, "2 × Kit Família")
        self.assertContains(r, "Gerar Pix de R$ 500,00")

    def test_cancelar_devolve_ao_estoque(self):
        pedido = self.reservar()
        r = self.client.post(reverse("pedidos:kit_pedido", args=[pedido.numero]), {"acao": "cancelar"}, follow=True)
        self.assertContains(r, "Compra do kit cancelada.")
        self.kit.refresh_from_db()
        self.assertEqual(self.kit.ocupados, 0)

    def test_outro_comprador_nao_ve_o_pedido(self):
        pedido = self.reservar()
        self.client.force_login(self.comprador("ana@exemplo.test", cpf=None))
        self.assertEqual(self.client.get(reverse("pedidos:kit_pedido", args=[pedido.numero])).status_code, 404)


class Pagar(ComKitAVenda):
    def test_pix_pago_gera_cupons_e_mostra_meus_kits(self):
        pedido = self.reservar(2)
        url = reverse("pedidos:kit_pedido", args=[pedido.numero])
        self.client.post(url, {"acao": "pix"})
        tela = self.client.get(url)
        self.assertContains(tela, "Aguardando pagamento")
        self.assertContains(tela, "O kit continua separado para você")
        situacao = reverse("pedidos:kit_situacao", args=[pedido.numero])
        self.assertContains(self.client.get(situacao), "Aguardando pagamento")
        self.assertContains(self.client.get(reverse("pedidos:meus_kits")), "Ver o Pix")
        cobranca = Cobranca.objects.get(pedido=pedido)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(processar_aviso("ev-k", cobranca.id_externo, Decimal("500"), {}, timezone.now()), "processado")
        r = self.client.get(situacao)
        self.assertEqual((r.status_code, r["HX-Redirect"]), (204, url))
        tela = self.client.get(url)
        self.assertContains(tela, f"Kit pago! Pedido #{pedido.numero}")
        self.assertContains(tela, 'class="com-icone situacao-ok"')  # situação do cupom com ícone, igual a Meus kits
        self.assertContains(tela, "Ver meus cupons")
        cupons = Cupom.objects.filter(kit_vendido__pedido=pedido)
        self.assertEqual(cupons.count(), 4)
        self.assertEqual(set(cupons.values_list("titular", flat=True)), {self.maria.pk})
        self.assertEqual(len(mail.outbox), 2)
        meus = self.client.get(reverse("pedidos:meus_kits"))
        self.assertContains(meus, "Kit Família", count=2)
        for c in cupons:
            self.assertContains(meus, c.codigo)
        # 3.1ª revisão de UX: o que resta usar em destaque; o histórico em segundo plano.
        self.assertContains(meus, "<strong>5 usos disponíveis</strong><br><small class=\"apoio\">0 de 5 usados</small>")
        self.assertNotContains(meus, "Usar cupom")  # venda de ingressos fechada
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS).update(estado_manual=JanelaVenda.Manual.ABERTA)
        meus = self.client.get(reverse("pedidos:meus_kits"))
        self.assertContains(meus, "Usar cupom")
        self.assertContains(meus, f"?cupom={cupons.first().codigo}")

    def test_emails_do_kit_dizem_o_que_foi_pago_e_trazem_cada_cupom(self):
        pedido = self.reservar()
        url = reverse("pedidos:kit_pedido", args=[pedido.numero])
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(url, {"acao": "pix"})
        falta = mail.outbox[-1]
        self.assertEqual(falta.subject, f"Pagamento pendente · {self.kit.nome} · #{pedido.numero}")
        self.assertIn(f"- {self.kit.nome} · {self.e.nome}", falta.body)
        self.assertIn("Total do pedido: R$ 250,00", falta.body)
        self.assertIn("o kit volta à venda", falta.body)
        self.assertNotIn("lugares", falta.body)  # kit não reserva lugar
        cobranca = Cobranca.objects.get(pedido=pedido)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-k2", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        corpo = mail.outbox[0].body
        self.assertIn(f"Recebemos R$ 250,00 pelo {self.kit.nome} ({self.e.nome}).", corpo)
        self.assertNotIn("Usar cupom", corpo)  # venda de ingressos ainda fechada
        for c in Cupom.objects.filter(kit_vendido__pedido=pedido):
            self.assertIn(f"- {c.codigo}: ", corpo)
        self.assertIn(f"Ver saldo em Meus kits: {settings.SITE_URL}{reverse('pedidos:meus_kits')}", corpo)
        # Meus kits no celular: cada célula com o próprio rótulo, para virar cartão.
        meus = self.client.get(reverse("pedidos:meus_kits"))
        self.assertContains(meus, 'data-rotulo="Usos"')
        self.assertContains(meus, 'class="cupom-acao"')

    def test_pix_vencido_devolve_o_kit(self):
        pedido = self.reservar()
        url = reverse("pedidos:kit_pedido", args=[pedido.numero])
        self.client.post(url, {"acao": "pix"})
        Pedido.objects.filter(pk=pedido.pk).update(pagamento_expira_em=timezone.now() - timedelta(seconds=1))
        r = self.client.get(url)
        self.assertContains(r, "O prazo do kit terminou")
        self.assertContains(r, "Comprar de novo")
        self.assertContains(r, "Comprar de novo")
        self.kit.refresh_from_db()
        self.assertEqual(self.kit.ocupados, 0)
        self.assertEqual(Cobranca.objects.get(pedido=pedido).situacao, "expirada")

    @override_settings(DEBUG=True)
    def test_simular_pagamento(self):
        pedido = self.reservar()
        url = reverse("pedidos:kit_pedido", args=[pedido.numero])
        self.client.post(url, {"acao": "pix"})
        self.assertContains(self.client.get(url), "Simular pagamento")
        self.client.post(url, {"acao": "simular"})
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.CONFIRMADO)
        self.assertEqual(Cupom.objects.filter(kit_vendido__pedido=pedido).count(), 2)

    def test_pedido_de_kit_nao_abre_na_tela_de_ingressos(self):
        pedido = self.reservar()
        self.assertEqual(self.client.get(reverse("pedidos:pagamento", args=[pedido.numero])).status_code, 404)

    def test_meus_kits_vazio_e_kit_emitido(self):
        self.client.force_login(self.maria)
        vazio = self.client.get(reverse("pedidos:meus_kits"))
        self.assertContains(vazio, "Você ainda não tem kits.")
        self.assertContains(vazio, f'href="{reverse("venda_kits")}">Ver kits à venda')  # não mais "Kits e pacotes" do evento
        from kits import servicos as sv
        sv.emitir_sem_cobranca(self.kit, self.maria, self.adm, timezone.now())
        self.assertContains(self.client.get(reverse("pedidos:meus_kits")), "Emitido sem cobrança")


class TextosDaCompra(SimpleTestCase):
    """Avaliação com 100 contas (30/12/2026): sem a conta repetida e com a frase do uso inteira."""

    def test_uso_com_venda_aberta_le_como_frase(self):
        from unittest import mock

        from kits import compra
        with mock.patch.object(compra.sv, "venda_ingressos_aberta", return_value=True):
            self.assertEqual(compra.uso_dos_cupons(None, None), "até o fim das vendas (a venda de ingressos já está aberta).")

    def test_tela_sem_conta_repetida(self):
        from pathlib import Path

        html = (Path(settings.BASE_DIR) / "kits/templates/kits/comprar.html").read_text(encoding="utf-8")
        self.assertNotIn("kit{{ quantidade|pluralize }} =", html)
        self.assertIn("{% if quantidade > 1 %} ({{ c.n_cupons }} por kit){% endif %}", html)
