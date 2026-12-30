"""Microinterações (avaliação de referências de UI, 30/12/2026): carregadas em toda página, com proteção
para "reduzir movimento", e os botões de envio demorado marcados para não aceitar o segundo clique."""

from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

ESTATICOS = Path(settings.BASE_DIR) / "static"


class CssDeMovimento(SimpleTestCase):
    def test_reduzir_movimento_e_duracoes_padronizadas(self):
        css = (ESTATICOS / "app.css").read_text()
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)
        self.assertIn("--ms-duracao-rapida", css)
        self.assertNotIn("transition: all", css)  # anima só a propriedade certa
        self.assertNotIn("transition: transform .15s", css)  # usa as durações padronizadas

    def test_templates_marcam_os_envios_demorados(self):
        raiz = Path(settings.BASE_DIR)
        for arquivo, texto in [("pedidos/templates/pedidos/_meios.html", 'data-processando="Processando…"'),
                               ("cupons/templates/cupons/lote_novo.html", 'data-processando="Gerando códigos…"'),
                               ("kits/templates/kits/comprar.html", 'data-processando="Separando o kit…"'),
                               ("kits/templates/kits/parcela.html", 'data-processando="Gerando Pix…"')]:
            self.assertIn(texto, (raiz / arquivo).read_text(), arquivo)


class ScriptEmTodaPagina(TestCase):
    def test_movimento_js_no_base(self):
        r = self.client.get(reverse("inicio"))
        self.assertContains(r, "/static/movimento.js")
