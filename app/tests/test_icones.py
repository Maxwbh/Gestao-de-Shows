"""Padrão de ícones (docs/aplicacao/padrao-de-icones.md, catálogo em configuracoes/icones.py).

Como no Gestão de Contratos: um ícone, um significado; todo ícone usado está no catálogo; o menu do
painel não repete ícone em duas áreas; cada tipo de entrada comum tem o seu ícone.
"""
import re
from collections import Counter
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from cadastros.models import TipoEntrada
from configuracoes import icones
from tests.test_eventos import Base

RAIZ = Path(settings.BASE_DIR)
INCLUDE = re.compile(r'icones/([a-z0-9-]+)\.html')


def _templates():
    for p in RAIZ.rglob("*.html"):
        if "icones" not in p.parts and "node_modules" not in p.parts:
            yield p


class Catalogo(SimpleTestCase):
    def test_cada_icone_aparece_uma_vez_no_catalogo(self):
        repetidos = [n for n, c in Counter(icones.nomes()).items() if c > 1]
        self.assertEqual(repetidos, [], "Um ícone, um significado")

    def test_catalogo_e_arquivos_batem(self):
        arquivos = {p.stem for p in (RAIZ / "templates" / "icones").glob("*.html")}
        self.assertEqual(set(icones.nomes()) - arquivos, set(), "No catálogo sem arquivo")
        self.assertEqual(arquivos - set(icones.nomes()), set(), "Arquivo fora do catálogo")

    def test_todo_icone_usado_esta_no_catalogo(self):
        fora = [f"{p.relative_to(RAIZ)}: {n}" for p in _templates()
                for n in INCLUDE.findall(p.read_text(encoding="utf-8")) if n not in icones.nomes()]
        self.assertEqual(fora, [])

    def test_icones_sao_decorativos(self):
        for p in (RAIZ / "templates" / "icones").glob("*.html"):
            self.assertIn('aria-hidden="true"', p.read_text(encoding="utf-8"), p.name)

    def test_menu_do_painel_nao_repete_icone(self):
        texto = (RAIZ / "templates" / "painel" / "base.html").read_text(encoding="utf-8")
        areas = re.findall(r'icones/([a-z0-9-]+)\.html" %\}<span class="menu-rotulo">([^<{]+)', texto)
        por_icone = {}
        for nome, area in areas:
            if nome != "calendar":  # evento atual e Meus eventos são a mesma área
                por_icone.setdefault(nome, set()).add(area.strip())
        self.assertEqual({n: a for n, a in por_icone.items() if len(a) > 1}, {})
        self.assertNotIn("ticket", por_icone, "ticket é o ingresso, não a Bilheteria")


class IconeDoTipoDeEntrada(TestCase):
    def tipo(self, nome, **kw):
        dados = {"regra_preco": "percentual", "percentual_inteira": 50, "eh_meia_entrada": True} | kw
        return TipoEntrada(nome=nome, **dados)

    def test_tipos_comuns_tem_icones_diferentes(self):
        casos = {
            "Inteira": self.tipo("Inteira", percentual_inteira=100, eh_meia_entrada=False),
            "Meia-entrada estudante": self.tipo("Meia-entrada estudante"),
            "Meia-entrada idoso (60+)": self.tipo("Meia-entrada idoso (60+)"),
            "Meia-entrada PCD": self.tipo("Meia-entrada PCD"),
            "ID Jovem": self.tipo("ID Jovem"),
            "Professor": self.tipo("Professor"),
            "Criança": self.tipo("Criança", regra_preco="gratuito", percentual_inteira=None, eh_meia_entrada=False),
            "Meia promocional": self.tipo("Meia promocional"),
        }
        obtidos = {n: t.icone for n, t in casos.items()}
        self.assertEqual(obtidos, {
            "Inteira": "ticket", "Meia-entrada estudante": "graduation-cap", "Meia-entrada idoso (60+)": "hand-heart",
            "Meia-entrada PCD": "accessibility", "ID Jovem": "id-card", "Professor": "book-open", "Criança": "baby",
            "Meia promocional": "ticket-percent",
        })
        self.assertTrue(set(obtidos.values()) <= set(icones.nomes()))

    def test_rotulo_curto_tambem_decide_e_sem_acento(self):
        self.assertEqual(self.tipo("Meia especial", rotulo_curto="60+").icone, "hand-heart")
        self.assertEqual(self.tipo("MEIA ESTUDANTIL").icone, "graduation-cap")


class PaginaDeComponentes(Base):
    def test_catalogo_lista_os_icones(self):
        self.client.force_login(self.adm)
        r = self.client.get(reverse("configuracoes:componentes"))
        self.assertContains(r, 'id="cat-icones"')
        for nome in ("graduation-cap", "store", "scale", "shield-alert"):
            self.assertContains(r, f"<code>{nome}</code>")
