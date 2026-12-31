"""Alertas e confirmações no modelo do gestao-contrato (pedido do usuário, 31/12/2026).

Confirmação: uma janela só ({% confirmar_acao %}), com título, ×, mensagem, Cancelar e o botão da ação.
Alerta: as mensagens do sistema viram avisos flutuantes com ×; erro e atenção têm role="alert".
"""
import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.contrib.messages import constants
from django.contrib.messages.storage.base import Message
from django.template import Context, Template, TemplateSyntaxError
from django.test import RequestFactory, SimpleTestCase, TestCase
from django.urls import reverse

from tests.test_eventos import Base

RAIZ = Path(settings.BASE_DIR)


def _janela(**kw):
    args = " ".join(f'{k}="{v}"' for k, v in kw.items())
    req = RequestFactory().get("/")
    req.user, req.session = AnonymousUser(), {}
    return Template('{% load confirmar %}{% confirmar_acao "Excluir X?" ' + args + ' %}<p>Corpo</p>{% endconfirmar_acao %}').render(
        Context({"request": req}))


class Componente(TestCase):
    def test_janela_com_titulo_cancelar_e_acao(self):
        html = _janela(acao="excluir", texto="Excluir modelo", cancelar="/volta/")
        self.assertIn('<dialog class="confirmar-dialogo" open data-modal role="alertdialog"', html)
        self.assertIn('<h2 id="confirmar-titulo">Excluir X?</h2>', html)
        self.assertIn('<input type="hidden" name="confirmar" value="1">', html)
        self.assertIn('name="acao" value="excluir"', html)
        self.assertIn("<p>Corpo</p>", html)
        self.assertEqual(html.count('href="/volta/" data-cancelar'), 2)  # × e Cancelar
        self.assertIn('aria-label="Fechar"', html)
        self.assertIn("alerta.js", html)

    def test_perigo_e_vermelho_e_o_foco_comeca_em_cancelar(self):
        html = _janela(acao="excluir", texto="Excluir", cancelar="/v/", variante="perigo")
        self.assertIn("confirmar-dialogo confirmar-perigo", html)
        self.assertIn("botao-perigo", html)
        self.assertRegex(html, r'data-cancelar autofocus>')
        self.assertNotRegex(html, r'value="excluir" autofocus')
        self.assertRegex(_janela(acao="publicar", texto="Publicar", cancelar="/v/"), r'value="publicar" autofocus')

    def test_variante_fora_do_padrao_e_recusada(self):
        with self.assertRaises(TemplateSyntaxError):
            _janela(acao="x", texto="X", cancelar="/v/", variante="aviso")

    def test_nenhuma_tela_monta_confirmacao_propria(self):
        """Toda confirmação passa pelo componente: nada de role="alertdialog" nem caixas antigas nos templates."""
        permitidos = {"_confirmar.html", "_sem_lugar.html"}  # o alerta "sem lugar" é um aviso com OK, não confirmação
        achados = []
        for p in RAIZ.rglob("*.html"):
            if "staticfiles" in p.parts or p.name in permitidos:
                continue
            texto = p.read_text(encoding="utf-8")
            if re.search(r'role="alertdialog"|confirmar-cancelamento|regerar-confirmar|class="confirmacao"', texto):
                achados.append(str(p.relative_to(RAIZ)))
        self.assertEqual(achados, [])


class Avisos(SimpleTestCase):
    def _render(self, *msgs):
        return Template('{% include "_avisos.html" %}').render(Context({"messages": list(msgs)}))

    def test_mensagens_viram_avisos_flutuantes_com_fechar(self):
        html = self._render(Message(constants.SUCCESS, "Salvo."), Message(constants.ERROR, "Falhou."))
        self.assertIn('class="avisos-flutuantes"', html)
        self.assertIn('class="aviso aviso-success aviso-flutuante" role="status"><p>Salvo.</p>', html)
        self.assertIn('class="aviso aviso-error aviso-flutuante" role="alert"><p>Falhou.</p>', html)
        self.assertEqual(html.count("data-fechar-aviso"), 2)

    def test_sem_mensagens_nao_ha_caixa(self):
        self.assertNotIn("avisos-flutuantes", self._render())

    def test_script_com_avisar_e_tempo_so_para_sucesso_e_informacao(self):
        js = (RAIZ / "static" / "avisos.js").read_text(encoding="utf-8")
        self.assertIn("window.avisar", js)
        self.assertIn('var SOMEM = ["success", "info"]', js)


class NaTela(Base):
    def setUp(self):
        self.client.force_login(self.adm)

    def test_confirmacao_do_local_na_janela_padrao(self):
        url = reverse("cadastros:situacao_local", args=[self.unifemm.pk])
        r = self.client.get(self.client.post(url, {"acao": "inativar"}).url)
        self.assertContains(r, "confirmar-dialogo")
        self.assertContains(r, "Inativar “" + self.unifemm.nome + "”?")
        self.assertContains(r, f'action="{url}"')
        self.assertContains(r, "Confirmar inativação")


class TopoDoComprador(SimpleTestCase):
    def test_carrinho_tem_nome_para_leitor_de_tela_quando_vira_icone(self):
        html = (RAIZ / "templates" / "base.html").read_text(encoding="utf-8")
        self.assertIn('class="menu-topo-carrinho" title="Carrinho"', html)
        self.assertIn('<span class="menu-topo-texto">Carrinho</span>', html)
