"""Versão HTML dos e-mails (revisão dos e-mails de compra): montada do texto do modelo, que vai junto."""
from django.core import mail
from django.test import SimpleTestCase

from comum.email_html import html_de
from tests.test_emissao import Pago

TEXTO = ("Olá, Ana.\n\nSeu ingresso para Mostra está pronto.\n\nSessão: 24/03/2027 20:00\nLocal: Teatro <Central>\n\n"
         "Abrir ingresso: https://x.test/ingresso/ABC/?a=1&b=2\n\nAdicione à sua agenda:\nGoogle Agenda: https://g.test/\n"
         "Outlook: https://o.test/\n\nSeus cupons:\n- KIT-AB12: 20% de desconto · 1 uso\n  Usar cupom KIT-AB12: https://c.test/?cupom=KIT-AB12\n"
         "- KIT-CD34: desconto a definir · 5 usos\n  O desconto deste cupom ainda será informado por e-mail.\n\n"
         "Crie sua conta com este e-mail para ver o ingresso no site:\nhttps://x.test/criar-conta/\n")


class Montagem(SimpleTestCase):
    def test_botoes_cartao_lista_e_escape(self):
        h = html_de("Ingresso de Ana", TEXTO)
        self.assertIn('href="https://x.test/ingresso/ABC/?a=1&amp;b=2"', h)
        self.assertIn(">Abrir ingresso</a>", h)
        self.assertIn(">Google Agenda</a>", h)
        self.assertIn(">Usar cupom KIT-AB12</a>", h)
        self.assertIn(">Criar minha conta</a>", h)
        self.assertIn("Teatro &lt;Central&gt;", h)  # texto do modelo sempre escapado
        self.assertIn("KIT-CD34", h)
        self.assertNotIn("https://c.test/?cupom=KIT-CD34", h)
        self.assertEqual(h.count("background:#174bc6;color:#ffffff;border:1px solid"), 1)  # só um botão principal


class IngressoComHtml(Pago):
    def test_ingresso_vai_com_texto_e_html(self):
        self.pagar(1, 0)
        m = next(m for m in mail.outbox if m.attachments)
        self.assertIn("Abrir meu ingresso: http", m.body)
        html, tipo = m.alternatives[0]
        self.assertEqual(tipo, "text/html")
        self.assertIn(">Abrir meu ingresso</a>", html)
        self.assertEqual(len(m.attachments), 2)  # PDF e agenda continuam anexos


class AgendaSemLinkPessoal(Pago):
    """2ª revisão: a agenda (.ics, Google, Outlook) nunca leva o link pessoal nem o código do ingresso."""

    def test_ics_e_texto_sem_link_nem_codigo(self):
        from urllib.parse import unquote

        from pedidos.models import Ingresso

        self.pagar(1, 0)
        m = next(m for m in mail.outbox if m.attachments)
        ing = Ingresso.objects.get(participante_email__in=m.to)
        ics = next(c for n, c, _t in m.attachments if n == "agenda.ics")
        for proibido in (ing.codigo_curto, "/ingresso/"):
            self.assertNotIn(proibido, ics)
        self.assertNotIn("calendar.google.com", m.body)
        self.assertNotIn("outlook.live.com", unquote(m.body))
        self.assertIn("agenda.ics anexo", m.body)
        self.assertEqual(m.body.count("/ingresso/"), 1)  # só no "Abrir meu ingresso"
        html = m.alternatives[0][0]
        self.assertIn(">Abrir meu ingresso</a>", html)
        self.assertIn("#142f64", html)  # cartão do ingresso com o nome do participante
        self.assertIn(ing.participante_nome, html)


class RespostaVaiParaAProdutora(Pago):
    """Decisão de 30/12/2026: o "responder para" dos e-mails é o contato da produtora."""

    def test_com_contato_responde_para_a_produtora(self):
        from configuracoes.models import Produtora
        Produtora.objects.update_or_create(id=1, defaults={
            "razao_social": "Escola Expressar Ltda.", "nome_fantasia": "Expressar Sete Lagoas", "cnpj": "11222333000181",
            "email_contato": "contato@expressar.test"})
        self.pagar(1, 0)
        m = next(m for m in mail.outbox if m.attachments)
        self.assertEqual(m.reply_to, ["contato@expressar.test"])
        self.assertIn("Se responder, sua mensagem vai para a produtora.", m.alternatives[0][0])
        self.assertNotIn("não recebe respostas", m.alternatives[0][0])

    def test_sem_contato_valido_avisa_que_nao_recebe_resposta(self):
        from comum import email_html
        from configuracoes.models import Produtora
        Produtora.objects.filter(pk=1).update(email_contato="")
        m = email_html.mensagem("Assunto", "Texto", to=["a@exemplo.test"])
        self.assertEqual(m.reply_to, [])
        self.assertIn("Este endereço não recebe respostas.", m.alternatives[0][0])
