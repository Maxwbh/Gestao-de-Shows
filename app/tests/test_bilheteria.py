"""Bilheteria: venda presencial com perfil próprio, entrada na hora e totais por meio (HU-085)."""
from datetime import timedelta

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from contas.models import MembroEquipe, Perfil, Usuario
from eventos.models import Sessao
from financeiro import painel
from pedidos.models import Ingresso, Pedido
from portaria.models import Entrada
from privacidade.models import RegistroAuditoria
from tests.test_compra import SENHA, Comprador


class Base(Comprador):
    def setUp(self):
        super().setUp()
        self.caixa = Usuario.objects.create_user("caixa@exemplo.test", SENHA, nome="Caio Caixa")
        MembroEquipe.objects.create(usuario=self.caixa, perfil=Perfil.BILHETERIA)
        self.client.force_login(self.caixa)
        self.url = reverse("bilheteria:vender", args=[self.sessao.pk])

    def vender(self, inteiras=2, meias=0, **extra):
        dados = {f"q-{self.tipo.pk}-{self.inteira.pk}": inteiras, f"q-{self.tipo.pk}-{self.meia.pk}": meias, **extra}
        return self.client.post(self.url, dados)


class Venda(Base):
    def test_perfil_bilheteria_entra_direto_e_so_na_bilheteria(self):
        self.client.logout()
        r = self.client.post(reverse("login"), {"username": "caixa@exemplo.test", "password": SENHA})
        self.assertRedirects(r, reverse("bilheteria:lista"), fetch_redirect_response=False)
        lista = self.client.get(reverse("bilheteria:lista"))
        self.assertContains(lista, self.e.nome)
        self.assertEqual(self.client.get(reverse("eventos:lista")).status_code, 403)
        self.assertEqual(self.client.get(reverse("portaria:lista")).status_code, 403)
        self.client.force_login(self.comprador())
        self.assertEqual(self.client.get(reverse("bilheteria:lista")).status_code, 403)

    def test_venda_em_dinheiro_libera_a_entrada_e_conta_os_lugares(self):
        antes = Sessao.objects.get(pk=self.sessao.pk).ocupados
        r = self.vender(2, 1, meio="dinheiro", documento_meia="1")
        self.assertRedirects(r, self.url)
        pedido = Pedido.objects.get(origem=Pedido.Origem.BILHETERIA)
        self.assertEqual((pedido.situacao, pedido.meio_pagamento, pedido.total), (Pedido.Situacao.CONFIRMADO, "dinheiro", 200))
        self.assertEqual(pedido.emitido_por, self.caixa)
        self.assertEqual(Sessao.objects.get(pk=self.sessao.pk).ocupados, antes + 3)
        ingressos = Ingresso.objects.filter(item__pedido=pedido)
        self.assertEqual({i.situacao for i in ingressos}, {Ingresso.Situacao.USADO})
        self.assertEqual(Entrada.objects.filter(ingresso__in=ingressos, origem="bilhet").count(), 3)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="bilheteria.venda").exists())
        tela = self.client.get(self.url)
        self.assertContains(tela, f"#{pedido.numero}")
        self.assertContains(tela, "R$ 200,00")
        self.assertEqual(len(mail.outbox), 0)

    def test_validacoes(self):
        self.assertContains(self.vender(0), "Escolha ao menos 1 ingresso")
        self.assertContains(self.vender(1), "Escolha como a pessoa pagou")
        self.assertContains(self.vender(0, 1, meio="pix_pos"), "Confira o documento da meia-entrada")
        self.assertContains(self.vender(1, meio="cartao_pos", email="x"), "E-mail inválido")
        self.assertFalse(Pedido.objects.filter(origem=Pedido.Origem.BILHETERIA).exists())

    def test_sem_lugares_recusa(self):
        Sessao.objects.filter(pk=self.sessao.pk).update(ocupados=519)
        self.assertContains(self.vender(2, meio="dinheiro"), "Não há lugares")
        self.assertFalse(Pedido.objects.filter(origem=Pedido.Origem.BILHETERIA).exists())

    def test_email_opcional_envia_os_ingressos(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.vender(1, meio="cartao_pos", nome="Luiza Prado", email="luiza@exemplo.test")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["luiza@exemplo.test"])
        self.assertEqual(Ingresso.objects.get().participante_nome, "Luiza Prado")

    def test_desfazer_devolve_lugares_e_cancela(self):
        antes = Sessao.objects.get(pk=self.sessao.pk).ocupados
        self.vender(2, meio="pix_pos")
        pedido = Pedido.objects.get(origem=Pedido.Origem.BILHETERIA)
        url = reverse("bilheteria:desfazer", args=[pedido.pk])
        self.assertContains(self.client.post(url, {"motivo": "x"}), "Informe o motivo")
        self.assertRedirects(self.client.post(url, {"motivo": "Registrei a quantidade errada"}), self.url)
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.CANCELADO)
        self.assertEqual(Sessao.objects.get(pk=self.sessao.pk).ocupados, antes)
        self.assertFalse(Entrada.objects.exists())
        self.assertTrue(RegistroAuditoria.objects.filter(acao="bilheteria.desfazer").exists())

    def test_quem_vendeu_so_desfaz_em_15_minutos(self):
        self.vender(1, meio="dinheiro")
        pedido = Pedido.objects.get(origem=Pedido.Origem.BILHETERIA)
        Pedido.objects.filter(pk=pedido.pk).update(confirmado_em=timezone.now() - timedelta(minutes=20))
        self.client.post(reverse("bilheteria:desfazer", args=[pedido.pk]), {"motivo": "Erro de registro"})
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.CONFIRMADO)
        self.client.force_login(self.adm)
        self.client.post(reverse("bilheteria:desfazer", args=[pedido.pk]), {"motivo": "Erro de registro"})
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, Pedido.Situacao.CANCELADO)

    def test_painel_financeiro_soma_por_meio(self):
        self.vender(1, meio="dinheiro")
        self.vender(1, meio="cartao_pos")
        r = painel.resultado(self.e, painel.Periodo())
        meios = {m["chave"]: m["valor"] for m in r.por_meio}
        self.assertEqual(meios, {"dinheiro": 80, "cartao_pos": 80})
        linhas = painel.pedidos(self.e, painel.Periodo())
        self.assertEqual({li["meio"] for li in linhas}, {"Bilheteria: dinheiro", "Bilheteria: cartão na maquininha"})
