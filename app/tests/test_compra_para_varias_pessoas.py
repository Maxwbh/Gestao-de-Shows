"""Compra para várias pessoas (HU-059) e ingressos em meu nome (HU-067).

Cenário de aceite da HU-059: João compra 5 ingressos para joao, maria, mario, luiza e Maria João.
"""
import re
from datetime import timedelta

from django.contrib.messages import get_messages
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from contas.models import Usuario
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos.models import Ingresso, Pedido
from portaria import checkin
from tests.test_compra import SENHA, Comprador

PESSOAS = [
    ("joao", "joao@email.com.br"),
    ("maria", "maria@email.com.br"),
    ("mario", "mario@email.com.br"),
    ("luiza", "luiza@email.com.br"),
    ("Maria João", "Maria.Joao@email.com"),
]


class CincoPessoas(Comprador):
    def setUp(self):
        super().setUp()
        self.joao = self.comprador("joao@email.com.br")
        Usuario.objects.filter(pk=self.joao.pk).update(nome="João Silva")
        self.client.force_login(self.joao)
        self.adicionar(5, 0)
        self.carrinho(acao="continuar")
        self.pedido = Pedido.objects.get(comprador=self.joao)
        self.itens = list(self.pedido.itens.order_by("pk"))

    def enviar_participantes(self, pessoas=PESSOAS, **extra):
        dados = {}
        for item, (nome, email) in zip(self.itens, pessoas, strict=True):
            dados[f"nome-{item.pk}"], dados[f"email-{item.pk}"] = nome, email
        dados.update(extra)
        return self.client.post(reverse("pedidos:participantes", args=[self.pedido.numero]), dados)

    def pagar(self):
        r = self.enviar_participantes()
        self.assertRedirects(r, reverse("pedidos:pagamento", args=[self.pedido.numero]), fetch_redirect_response=False)
        self.client.post(reverse("pedidos:pagamento", args=[self.pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=self.pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-1", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        self.ings = list(Ingresso.objects.filter(item__pedido=self.pedido).order_by("item_id"))
        self.assertEqual({i.situacao for i in self.ings}, {"disponivel"})

    def conta_de(self, email, confirmado=True):
        u = Usuario.objects.create_user(email, SENHA, nome="Convidada")
        if confirmado:
            Usuario.objects.filter(pk=u.pk).update(email_confirmado_em=timezone.now())
            u.refresh_from_db()
        return u

    def email_de(self, endereco):
        return next(m for m in mail.outbox if m.to == [endereco])


class CenarioDeAceite(CincoPessoas):
    def test_cada_um_recebe_so_o_proprio_ingresso(self):
        mail.outbox.clear()
        self.pagar()
        ingressos = [m for m in mail.outbox if not m.subject.startswith("Compra confirmada")]
        self.assertEqual(sorted(m.to[0] for m in ingressos), sorted(e.lower() for _, e in PESSOAS))
        resumo = [m for m in mail.outbox if m.subject.startswith("Compra confirmada")]  # um resumo ao comprador, sem os ingressos
        self.assertEqual(len(resumo), 1)
        self.assertEqual(resumo[0].attachments, [])
        for ing in self.ings:
            self.assertNotIn(ing.codigo_curto, resumo[0].body)
        self.assertEqual(self.ings[4].participante_email, "maria.joao@email.com")
        for ing in self.ings:
            corpo = self.email_de(ing.participante_email).body
            self.assertIn(ing.codigo_curto, corpo)
            for outro in self.ings:
                if outro != ing:
                    self.assertNotIn(outro.codigo_curto, corpo)
        # Quem ganhou o ingresso é convidado a criar conta com o próprio e-mail; o comprador, não.
        self.assertNotIn("Crie sua conta", self.email_de("joao@email.com.br").body)
        corpo_maria = self.email_de("maria@email.com.br").body
        self.assertIn("Crie sua conta com este e-mail para ver o ingresso no site", corpo_maria)
        self.assertIn("/criar-conta/?email=maria%40email.com.br", corpo_maria)

    def test_joao_ve_os_cinco_uma_vez_cada(self):
        self.pagar()
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        for ing in self.ings:
            self.assertContains(tela, f'href="/ingresso/{ing.codigo_curto}/"', count=1)
        self.assertNotContains(tela, "Comprado por")

    def test_maria_ve_so_o_dela_depois_de_confirmar_o_email(self):
        self.pagar()
        maria = self.conta_de("maria@email.com.br", confirmado=False)
        self.client.force_login(maria)
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, "Confirme seu e-mail para ver os ingressos em seu nome")
        self.assertNotContains(tela, self.ings[1].codigo_curto)
        self.assertEqual(self.client.get(reverse("pedidos:ingresso", args=[self.ings[1].codigo_curto])).status_code, 404)

        Usuario.objects.filter(pk=maria.pk).update(email_confirmado_em=timezone.now())
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertNotContains(tela, "Confirme seu e-mail")
        self.assertContains(tela, f'href="/ingresso/{self.ings[1].codigo_curto}/"')
        self.assertContains(tela, "Comprado por João")
        for outro in (0, 2, 3, 4):  # nem o da Maria João, apesar do nome parecido
            self.assertNotContains(tela, self.ings[outro].codigo_curto)
        self.assertNotContains(tela, f"#{self.pedido.numero}")
        self.assertNotContains(tela, "Cancelar ingresso")

        pagina = self.client.get(reverse("pedidos:ingresso", args=[self.ings[1].codigo_curto]))
        self.assertContains(pagina, "Comprado por João. Para cancelar ou trocar, fale com quem comprou.")
        self.assertNotContains(pagina, f"#{self.pedido.numero}")
        self.assertNotContains(pagina, "de 5")
        self.assertEqual(self.client.get(reverse("pedidos:ingresso_pdf", args=[self.ings[1].codigo_curto])).status_code, 200)
        self.assertEqual(self.client.get(reverse("pedidos:ingresso", args=[self.ings[4].codigo_curto])).status_code, 404)

    def test_maria_joao_entra_com_o_email_em_maiusculas(self):
        self.pagar()
        self.client.force_login(self.conta_de("Maria.Joao@email.com"))
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, f'href="/ingresso/{self.ings[4].codigo_curto}/"')
        self.assertNotContains(tela, self.ings[1].codigo_curto)

    def test_erro_mostra_o_atalho_para_o_ingresso_a_corrigir(self):
        """2ª revisão de UX: "3/3 preenchidos" com um e-mail inválido. Agora o atalho leva ao campo com erro."""
        pessoas = list(PESSOAS)
        pessoas[2] = ("mario", "mario-sem-arroba")
        r = self.enviar_participantes(pessoas)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, f'<a class="botao" href="#email-{self.itens[2].pk}">Corrigir ingresso 3</a>', html=False)
        self.assertNotContains(self.enviar_participantes(), "Corrigir ingresso", status_code=302)

    def test_reserva_conferida_no_servidor_quando_o_contador_zera(self):
        """3ª revisão de UX: vencida a reserva, a barra seguia com a hora antiga e "Ir para pagamento"."""
        url = reverse("pedidos:reserva", args=[self.pedido.numero])
        d = self.client.get(url).json()
        self.assertFalse(d["vencida"])
        self.assertGreater(d["segundos"], 0)
        tela = self.client.get(reverse("pedidos:participantes", args=[self.pedido.numero]))
        self.assertContains(tela, f'data-reserva-url="{url}"')
        self.assertContains(tela, "data-barra-prazo")
        Pedido.objects.filter(pk=self.pedido.pk).update(reserva_expira_em=timezone.now() - timedelta(seconds=5))
        d = self.client.get(url).json()
        self.assertEqual((d["vencida"], d["fim"], d["segundos"]), (True, None, 0))
        # Outro comprador não consulta a reserva.
        self.client.force_login(self.conta_de("outra@email.com.br"))
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_portaria_acha_maria_e_maria_joao_e_ignora_acento(self):
        self.pagar()
        achados = checkin.buscar(self.sessao, "maria")
        self.assertEqual({a["ingresso"].pk for a in achados}, {self.ings[1].pk, self.ings[4].pk})
        self.assertEqual({a["email"] for a in achados}, {"m***@email.com.br", "m***@email.com"})
        self.assertEqual({a["ingresso"].pk for a in checkin.buscar(self.sessao, "joao")}, {self.ings[0].pk, self.ings[4].pk})

    def test_email_corrigido_muda_o_ingresso_de_conta(self):
        self.pagar()
        maria, nova = self.conta_de("maria@email.com.br"), self.conta_de("maria.nova@email.com.br")
        Ingresso.objects.filter(pk=self.ings[1].pk).update(participante_email="maria.nova@email.com.br")
        self.client.force_login(maria)
        self.assertNotContains(self.client.get(reverse("pedidos:meus_ingressos")), self.ings[1].codigo_curto)
        self.client.force_login(nova)
        self.assertContains(self.client.get(reverse("pedidos:meus_ingressos")), self.ings[1].codigo_curto)

    def test_quem_ja_tem_conta_e_convidado_a_entrar(self):
        self.conta_de("luiza@email.com.br")
        mail.outbox.clear()
        self.pagar()
        corpo = self.email_de("luiza@email.com.br").body
        self.assertIn("Entre na sua conta para ver o ingresso no site", corpo)
        self.assertNotIn("Crie sua conta", corpo)


class RegrasDeNomeEEmail(CincoPessoas):
    def test_nome_com_menos_de_2_letras(self):
        pessoas = [("j", "joao@email.com.br"), *PESSOAS[1:]]
        r = self.enviar_participantes(pessoas)
        self.assertContains(r, "Informe pelo menos 2 letras no nome.")

    def test_erro_no_segundo_participante_aponta_e_mantem_os_outros(self):
        """Plano de UX, D4: o erro do 2º ingresso vai para o resumo com link e os outros dados ficam."""
        pessoas = [PESSOAS[0], ("Pedro", "pedro-sem-arroba"), *PESSOAS[2:]]
        r = self.enviar_participantes(pessoas)
        self.assertEqual(r.status_code, 200)
        segundo = self.itens[1].pk
        self.assertContains(r, f'<a href="#email-{segundo}">', html=False)
        self.assertContains(r, f'aria-describedby="email-{segundo}-erro"', html=False)
        for nome, email in (PESSOAS[0], PESSOAS[2], PESSOAS[4]):
            self.assertContains(r, f'value="{email.lower()}"', html=False)  # e-mail guardado em minúsculas
            self.assertContains(r, f'value="{nome}"', html=False)
        self.assertContains(r, 'value="pedro-sem-arroba"', html=False)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.situacao, Pedido.Situacao.RESERVADO)

    def test_mesmo_nome_e_email_pede_confirmacao(self):
        pessoas = [PESSOAS[0], PESSOAS[1], PESSOAS[2], ("Maria", "MARIA@email.com.br"), PESSOAS[4]]
        r = self.enviar_participantes(pessoas)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Os ingressos 2 e 4 estão com o mesmo nome e e-mail. É a mesma pessoa mais de uma vez?")
        r = self.enviar_participantes(pessoas, **{"confirmar-repetidos": "1"})
        self.assertRedirects(r, reverse("pedidos:pagamento", args=[self.pedido.numero]), fetch_redirect_response=False)

    def test_mesmo_email_com_nomes_diferentes_so_avisa(self):
        pessoas = [PESSOAS[0], PESSOAS[1], ("Pedrinho", "maria@email.com.br"), PESSOAS[3], PESSOAS[4]]
        r = self.enviar_participantes(pessoas)
        self.assertRedirects(r, reverse("pedidos:pagamento", args=[self.pedido.numero]), fetch_redirect_response=False)
        textos = [str(m) for m in get_messages(r.wsgi_request)]
        self.assertIn("Os ingressos 2 e 3 vão para o mesmo e-mail.", textos)


class PedidoPorPessoa(CincoPessoas):
    def test_envio_abertura_e_reenvio(self):
        self.pagar()
        url = reverse("pedidos:pedido", args=[self.pedido.numero])
        tela = self.client.get(url)
        self.assertContains(tela, "m***@email.com.br · E-mail: Enviado em ")
        self.assertContains(tela, "Ainda não abriu", count=5)
        # Plano de UX, D6: comprovante com total, meio e data do pagamento.
        self.assertContains(tela, "Comprovante do pagamento")
        self.assertContains(tela, "<dt>Total do pedido</dt><dd>R$ 400,00</dd>", html=True)
        self.assertContains(tela, "<dt>Pago em</dt>", html=False)

        # O comprador abrir o ingresso de outra pessoa não conta como abertura.
        self.client.get(reverse("pedidos:ingresso", args=[self.ings[1].codigo_curto]))
        self.ings[1].refresh_from_db()
        self.assertIsNone(self.ings[1].aberto_em)

        # A Maria abre pelo link do e-mail, sem conta.
        link = re.search(r"http://\S+(/ingresso/\S+)", self.email_de("maria@email.com.br").body).group(1)
        self.client.logout()
        self.assertEqual(self.client.get(link).status_code, 200)
        self.client.get(link)
        self.ings[1].refresh_from_db()
        primeira = self.ings[1].aberto_em
        self.assertIsNotNone(primeira)
        self.client.get(link)
        self.ings[1].refresh_from_db()
        self.assertEqual(self.ings[1].aberto_em, primeira)  # só a 1ª fica

        self.client.force_login(self.joao)
        tela = self.client.get(url)
        self.assertContains(tela, "Abriu em ")
        self.assertContains(tela, "Ainda não abriu", count=4)

        mail.outbox.clear()
        for _ in range(3):
            r = self.client.post(url, {"acao": f"reenviar-{self.ings[2].pk}"}, follow=True)
            self.assertContains(r, "Ingresso de mario reenviado para m***@email.com.br.")
        self.assertEqual([m.to for m in mail.outbox], [["mario@email.com.br"]] * 3)
        r = self.client.post(url, {"acao": f"reenviar-{self.ings[2].pk}"}, follow=True)
        self.assertContains(r, "já foi reenviado 3 vezes nesta hora")
        self.assertEqual(len(mail.outbox), 3)

    def test_nao_reenvia_ingresso_de_outro_pedido(self):
        self.pagar()
        outro = self.comprador("outra@email.com.br", cpf=None)
        self.client.force_login(outro)
        r = self.client.post(reverse("pedidos:pedido", args=[self.pedido.numero]), {"acao": f"reenviar-{self.ings[2].pk}"})
        self.assertEqual(r.status_code, 404)

    def test_ingresso_usado_nao_aparece_como_emitindo(self):
        self.pagar()
        Ingresso.objects.filter(pk=self.ings[1].pk).update(situacao="usado")
        tela = self.client.get(reverse("pedidos:pedido", args=[self.pedido.numero]))
        self.assertContains(tela, "Seus 5 ingressos estão prontos.")
        self.assertContains(tela, "Usado na entrada")
        self.assertNotContains(tela, "Emitindo")
