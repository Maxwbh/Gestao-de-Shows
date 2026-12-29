"""Versão HTML dos e-mails (revisão dos e-mails de compra): montada do texto do modelo, que vai junto."""
from django.core import mail
from django.test import SimpleTestCase

from comum.email_html import html_de
from tests.test_emissao import Pago

TEXTO = ("Olá, Ana.\n\nSeu ingresso para Mostra está pronto.\n\nSessão: 24/03/2027 20:00\nLocal: Teatro <Central>\n\n"
         "Abrir ingresso: https://x.test/ingresso/ABC/?a=1&b=2\n\nAdicione à sua agenda:\nGoogle Agenda: https://g.test/\n"
         "Outlook: https://o.test/\n\nSeus cupons:\n- KIT-AB12: 20% de desconto · 1 uso\n  Comprar com este cupom: https://c.test/?cupom=KIT-AB12\n"
         "- KIT-CD34: desconto a definir · 5 usos\n  O desconto deste cupom ainda será informado por e-mail.\n\n"
         "Crie sua conta com este e-mail para ver o ingresso no site:\nhttps://x.test/criar-conta/\n")


class Montagem(SimpleTestCase):
    def test_botoes_cartao_lista_e_escape(self):
        h = html_de("Ingresso de Ana", TEXTO)
        self.assertIn('href="https://x.test/ingresso/ABC/?a=1&amp;b=2"', h)
        self.assertIn(">Abrir ingresso</a>", h)
        self.assertIn(">Google Agenda</a>", h)
        self.assertIn(">Comprar com este cupom</a>", h)
        self.assertIn(">Criar minha conta</a>", h)
        self.assertIn("Teatro &lt;Central&gt;", h)  # texto do modelo sempre escapado
        self.assertIn("KIT-CD34", h)
        self.assertNotIn("https://c.test/?cupom=KIT-CD34", h)
        self.assertEqual(h.count("background:#174bc6;color:#ffffff;border:1px solid"), 1)  # só um botão principal


class IngressoComHtml(Pago):
    def test_ingresso_vai_com_texto_e_html(self):
        self.pagar(1, 0)
        m = next(m for m in mail.outbox if m.attachments)
        self.assertIn("Abrir ingresso: http", m.body)
        html, tipo = m.alternatives[0]
        self.assertEqual(tipo, "text/html")
        self.assertIn(">Abrir ingresso</a>", html)
        self.assertEqual(len(m.attachments), 2)  # PDF e agenda continuam anexos
