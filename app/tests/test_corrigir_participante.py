"""Corrigir os dados do participante (HU-061): nome e e-mail da mesma pessoa, com limite e prazo."""
import re
from datetime import timedelta

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from configuracoes.models import RegrasVenda
from eventos.models import Sessao
from pedidos.models import CorrecaoParticipante, Ingresso, Pedido
from tests.test_compra_para_varias_pessoas import CincoPessoas


class CorrigirParticipante(CincoPessoas):
    def setUp(self):
        super().setUp()
        self.pagar()
        self.maria = self.ings[1]
        self.url = reverse("pedidos:corrigir", args=[self.pedido.numero, self.maria.pk])
        self.pedido_url = reverse("pedidos:pedido", args=[self.pedido.numero])

    def corrigir(self, nome="maria", email="maria@email.com.br"):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(self.url, {"nome": nome, "email": email}, follow=True)

    def test_corrige_o_email_e_o_link_antigo_deixa_de_abrir(self):
        link_antigo = re.search(r"http://\S+(/ingresso/\S+)", self.email_de("maria@email.com.br").body).group(1)
        tela = self.client.get(self.pedido_url)
        self.assertContains(tela, "Corrigir dados", count=5)
        self.assertContains(self.client.get(self.url), "Resta 1 correção para este ingresso, até ")
        mail.outbox.clear()

        r = self.corrigir("Maria Souza", "Maria.Souza@Email.com.br")
        self.assertContains(r, "Dados corrigidos. O ingresso foi enviado para m***@email.com.br; o link enviado antes deixou de abrir.")
        self.maria.refresh_from_db()
        self.assertEqual((self.maria.participante_nome, self.maria.participante_email), ("Maria Souza", "maria.souza@email.com.br"))
        self.assertEqual(self.maria.item.participante_email, "maria.souza@email.com.br")
        self.assertEqual(self.maria.qr_token, self.ings[1].qr_token)  # o QR não muda
        self.assertEqual(self.maria.codigo_curto, self.ings[1].codigo_curto)
        self.assertEqual([m.to for m in mail.outbox], [["maria.souza@email.com.br"]])
        self.assertIn("Maria Souza", mail.outbox[0].body)

        c = CorrecaoParticipante.objects.get()
        self.assertEqual((c.usuario, c.nome_antes, c.email_antes), (self.joao, "maria", "maria@email.com.br"))
        self.assertContains(r, "Corrigido em ")
        self.assertContains(r, "nome maria → Maria Souza; e-mail m***@email.com.br → m***@email.com.br")
        self.assertContains(r, "Corrigir dados", count=4)  # o limite (1) acabou para a Maria

        self.client.logout()
        self.assertEqual(self.client.get(link_antigo).status_code, 302)  # pede login: o link não vale mais
        link_novo = re.search(r"http://\S+(/ingresso/\S+)", mail.outbox[0].body).group(1)
        self.assertEqual(self.client.get(link_novo).status_code, 200)

    def test_ingresso_passa_para_a_conta_do_email_novo(self):
        maria, nova = self.conta_de("maria@email.com.br"), self.conta_de("maria.souza@email.com.br")
        self.corrigir(email="maria.souza@email.com.br")
        self.client.force_login(maria)
        self.assertNotContains(self.client.get(reverse("pedidos:meus_ingressos")), self.maria.codigo_curto)
        self.client.force_login(nova)
        self.assertContains(self.client.get(reverse("pedidos:meus_ingressos")), self.maria.codigo_curto)

    def test_so_o_nome_manda_de_novo_ao_mesmo_email(self):
        mail.outbox.clear()
        r = self.corrigir("Maria Souza")
        self.assertContains(r, "O ingresso com o nome novo foi enviado para m***@email.com.br.")
        self.assertEqual([m.to for m in mail.outbox], [["maria@email.com.br"]])
        self.assertContains(r, "nome maria → Maria Souza")
        self.assertNotContains(r, "e-mail m***@email.com.br →")

    def test_validacoes(self):
        r = self.client.post(self.url, {"nome": "M", "email": "nao-e-email"})
        self.assertContains(r, "Informe pelo menos 2 letras no nome.")
        self.assertContains(r, "Informe um e-mail válido")
        r = self.client.post(self.url, {"nome": " maria ", "email": "MARIA@email.com.br"})
        self.assertContains(r, "Nada mudou.")
        self.assertFalse(CorrecaoParticipante.objects.exists())

    def regras_da_compra(self, **mudar):
        Pedido.objects.filter(pk=self.pedido.pk).update(regras_compra={**self.pedido.regras_compra, **mudar})

    def test_limite_configuravel(self):
        self.regras_da_compra(correcoes_por_ingresso=2)
        self.assertContains(self.client.get(self.url), "Restam 2 correções")
        self.assertContains(self.corrigir("Maria Souza"), "Dados corrigidos")
        self.assertContains(self.client.get(self.url), "Resta 1 correção para este ingresso")
        self.assertContains(self.corrigir("Maria S. Souza"), "Dados corrigidos")
        r = self.client.get(self.url, follow=True)
        self.assertContains(r, "Os dados deste ingresso já foram corrigidos 2 vezes, o limite deste evento.")
        self.assertEqual(CorrecaoParticipante.objects.count(), 2)

        self.regras_da_compra(correcoes_por_ingresso=0)
        r = self.client.get(self.pedido_url)
        self.assertNotContains(r, "Corrigir dados")

    def test_prazo_configuravel(self):
        Sessao.objects.filter(pk=self.sessao.pk).update(inicio=timezone.now() + timedelta(hours=20))
        r = self.client.post(self.url, {"nome": "Maria Souza", "email": "maria@email.com.br"}, follow=True)
        self.assertContains(r, "O prazo para corrigir terminou em ")
        self.assertNotContains(r, "Corrigir dados")
        self.regras_da_compra(correcao_ate_horas_antes=12)
        self.assertContains(self.corrigir("Maria Souza"), "Dados corrigidos")

    def test_mudar_as_regras_depois_nao_muda_o_pedido(self):
        """B7: o pedido segue as regras da compra; Regras de venda novas valem para pedidos novos."""
        RegrasVenda.objects.update_or_create(pk=1, defaults={"correcoes_por_ingresso": 0, "correcao_ate_horas_antes": 720})
        self.assertContains(self.corrigir("Maria Souza"), "Dados corrigidos")
        novo = Pedido.objects.create(numero=990001, tipo="ingressos", comprador=self.pedido.comprador,
                                     reserva_expira_em=timezone.now())
        self.assertEqual((novo.regras_compra["correcoes_por_ingresso"], novo.regras_compra["correcao_ate_horas_antes"]), (0, 720))

    def test_usado_ou_de_outro_pedido_nao_corrige(self):
        Ingresso.objects.filter(pk=self.maria.pk).update(situacao="usado")
        r = self.corrigir("Maria Souza")
        self.assertContains(r, "Só ingresso disponível pode ser corrigido.")
        self.assertFalse(CorrecaoParticipante.objects.exists())

        self.client.force_login(self.comprador("outra@email.com.br", cpf=None))
        self.assertEqual(self.client.get(reverse("pedidos:corrigir", args=[self.pedido.numero, self.ings[2].pk])).status_code, 404)

