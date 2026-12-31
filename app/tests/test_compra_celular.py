"""Compra no celular (avaliação com 100 contas, 30/12/2026).

Participantes: os preenchidos recolhem numa linha, a barra fixa mostra o progresso e o prazo da reserva.
Carrinho: barra fixa com total e Continuar no celular.
"""
from pathlib import Path
from zoneinfo import ZoneInfo

from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse

from tests.test_participantes_por_evento import DoisEventos

RAIZ = Path(settings.BASE_DIR)


class Participantes(DoisEventos):
    def test_barra_com_progresso_e_prazo_da_reserva(self):
        self.adicionar(2, 0)
        pedido = self.pedido()
        html = self.tela(pedido).content.decode()
        self.assertIn('<p class="part-barra-info"><span data-barra-prog>2 ingressos</span> · Reserva até <strong>', html)
        self.assertIn(pedido.reserva_expira_em.astimezone(ZoneInfo(settings.TIME_ZONE)).strftime("%H:%M"), html)


class Carrinho(DoisEventos):
    def test_barra_com_total_e_continuar(self):
        self.adicionar(1, 0)
        html = self.client.get(reverse("pedidos:carrinho")).content.decode()
        self.assertIn('<form method="post" class="carrinho-barra">', html)
        self.assertIn('class="carrinho-continuar"', html)
        self.assertRegex(html, r'(?s)class="carrinho-barra">.*?<small>1 ingresso</small> <strong>R\$ [\d.,]+</strong>'
                               r'.*?value="continuar">Continuar</button>')


class Recolher(SimpleTestCase):
    def test_script_recolhe_os_preenchidos_e_mantem_os_com_erro(self):
        js = (RAIZ / "static" / "participantes.js").read_text(encoding="utf-8")
        self.assertIn('completo(f) && !f.querySelector("[aria-invalid=true]") && !f.contains(document.activeElement)', js)
        self.assertIn('"Editar " + rotulo(f).toLowerCase()', js)
        self.assertIn("[data-barra-prog]", js)
