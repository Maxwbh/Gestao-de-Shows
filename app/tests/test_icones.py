"""Padrão de ícones (docs/aplicacao/padrao-de-icones.md, catálogo em configuracoes/icones.py).

Como no Gestão de Contratos: um ícone, um significado; todo ícone usado está no catálogo; o menu do
painel não repete ícone em duas áreas; o ícone do tipo de entrada vem da categoria cadastrada.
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
INCLUDE = re.compile(r'icones/([a-z0-9-]+)\.html|\{% icone "([a-z0-9-]+)"')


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
                for m in INCLUDE.findall(p.read_text(encoding="utf-8")) for n in m if n and n not in icones.nomes()]
        self.assertEqual(fora, [])

    def test_icones_sao_decorativos(self):
        for p in (RAIZ / "templates" / "icones").glob("*.html"):
            self.assertIn('aria-hidden="true"', p.read_text(encoding="utf-8"), p.name)

    def test_menu_do_painel_nao_repete_icone(self):
        texto = (RAIZ / "templates" / "painel" / "base.html").read_text(encoding="utf-8")
        areas = re.findall(r'\{% icone "([a-z0-9-]+)" %\}<span class="menu-rotulo">([^<{]+)', texto)
        self.assertGreater(len(areas), 15)
        por_icone = {}
        for nome, area in areas:
            if nome != "calendar":  # evento atual e Meus eventos são a mesma área
                por_icone.setdefault(nome, set()).add(area.strip())
        self.assertEqual({n: a for n, a in por_icone.items() if len(a) > 1}, {})
        self.assertNotIn("ticket", por_icone, "ticket é o ingresso, não a Bilheteria")
        self.assertEqual(por_icone.get("ticket-plus"), {"Bilheteria"})
        self.assertEqual(por_icone.get("landmark"), {"Conta de recebimento"})
        self.assertEqual(por_icone.get("wallet"), {"Carteira digital"})

    def test_tag_recusa_icone_fora_do_padrao(self):
        from django.template import Context, Template, TemplateSyntaxError
        self.assertIn("<svg", Template('{% load icones %}{% icone "plus" "icone-16" %}').render(Context()))
        self.assertIn('class="icone icone-16"', Template('{% load icones %}{% icone "plus" "icone-16" %}').render(Context()))
        with self.assertRaises(TemplateSyntaxError):
            Template('{% load icones %}{% icone "store" %}').render(Context())

    def test_sem_emoji_nos_templates(self):
        emoji = re.compile("[\u2300-\u23FF\u2600-\u26FF\u2B00-\u2BFF\U0001F000-\U0001FAFF\uFE0F]")  # ✓ e ✕ das etapas ficam
        achados = [str(p.relative_to(RAIZ)) for p in _templates() if emoji.search(p.read_text(encoding="utf-8"))]
        self.assertEqual(achados, [])

    def test_sem_setas_e_simbolos_de_texto_nos_templates(self):
        """Revisão geral (30/12/2026): voltar, avançar, ordenar, fechar e "feito" usam ícone, não ← ‹ ↑ ↓ ✓ ×.
        Ficam › nas trilhas e em caminhos de menu, e → entre preço antigo e novo (tipografia, não botão)."""
        glifos = re.compile("[←↑↓✓✔✕✗‹]|&times;|>×<")
        achados = [str(p.relative_to(RAIZ)) for p in _templates() if glifos.search(p.read_text(encoding="utf-8"))]
        self.assertEqual(achados, [])
        for js in ("rascunho.js", "participantes.js", "carrossel.js"):
            self.assertIsNone(re.search("[✓‹×]", (RAIZ / "static" / js).read_text(encoding="utf-8")), js)

    def test_selo_60_mais_e_proprio_e_usa_a_cor_do_texto(self):
        svg = (RAIZ / "templates" / "icones" / "age-60-plus.html").read_text(encoding="utf-8")
        self.assertIn(">60+</text>", svg)
        self.assertIn('fill="currentColor"', svg)
        self.assertNotIn("#", svg.split("<circle")[1], "Sem cor fixa: usa currentColor")


class IconeDoTipoDeEntrada(TestCase):
    """O ícone e o selo vêm da categoria cadastrada, não do nome (revisão do usuário, 30/12/2026)."""

    def tipo(self, categoria, nome="Tipo qualquer", **kw):
        return TipoEntrada(nome=nome, categoria=categoria, regra_preco="percentual", percentual_inteira=50, **kw)

    def test_cada_categoria_tem_icone_e_selo_curto(self):
        C = TipoEntrada.Categoria
        obtidos = {c: (self.tipo(c).icone, self.tipo(c).selo) for c in C.values}
        self.assertEqual(obtidos, {
            "inteira": ("", "Inteira"), "estudante": ("graduation-cap", "Estudante"), "id_jovem": ("id-card", "ID Jovem"),
            "idoso": ("", "60+"), "pcd": ("accessibility", "PCD"), "acompanhante": ("users-round", "Acompanhante"),
            "professor": ("book-open", "Professor"), "crianca": ("baby", "Criança"), "meia": ("ticket-percent", "Meia"),
            "cortesia": ("gift", "Cortesia"),
        })
        usados = {i for i, _ in obtidos.values() if i}
        self.assertTrue(usados <= set(icones.nomes()))
        self.assertEqual(len(usados), 8, "PCD e Acompanhante, e cada categoria, com ícones diferentes")

    def test_o_nome_nao_decide_o_icone(self):
        self.assertEqual(self.tipo("meia", nome="Meia-entrada estudante").icone, "ticket-percent")
        self.assertEqual(self.tipo("estudante", nome="Promoção da escola").icone, "graduation-cap")

    def test_outras_meias_usam_o_rotulo_curto(self):
        self.assertEqual(self.tipo("meia", rotulo_curto="Doador").selo, "Doador")
        self.assertEqual(self.tipo("idoso", rotulo_curto="Doador").selo, "60+")

    def test_nome_ao_lado_do_selo_nao_repete_o_selo(self):
        """Carrinho (pedido do usuário, 30/12/2026): "60+ Meia-entrada idoso (60+)" repetia o selo; vale para todos."""
        casos = {("idoso", "Meia-entrada idoso (60+)"): "Meia-entrada idoso", ("estudante", "Meia-entrada estudante"): "Meia-entrada",
                 ("professor", "Professor rede pública"): "Rede pública", ("crianca", "Criança até 5 anos"): "Até 5 anos",
                 ("inteira", "Inteira"): "", ("estudante", "Promoção da escola"): "Promoção da escola"}
        for (categoria, nome), esperado in casos.items():
            with self.subTest(nome=nome):
                self.assertEqual(self.tipo(categoria, nome=nome).nome_complemento, esperado)

    def test_tipos_da_instalacao_ficam_classificados(self):
        por_nome = dict(TipoEntrada.objects.values_list("nome_normalizado", "categoria"))
        self.assertEqual(por_nome.get("inteira"), "inteira")
        self.assertEqual(por_nome.get("meia-entrada estudante"), "estudante")
        self.assertEqual(por_nome.get("meia-entrada idoso (60+)"), "idoso")
        self.assertEqual(por_nome.get("meia-entrada pcd e acompanhante"), "pcd")
        self.assertEqual(por_nome.get("meia id jovem"), "id_jovem")


class PaginaDeComponentes(Base):
    def test_catalogo_lista_os_icones(self):
        self.client.force_login(self.adm)
        r = self.client.get(reverse("configuracoes:componentes"))
        self.assertContains(r, 'id="cat-icones"')
        for nome in ("graduation-cap", "ticket-plus", "arrow-left-right", "shield-alert", "age-60-plus"):
            self.assertContains(r, f"<code>{nome}</code>")
        self.assertContains(r, "<code>#047857</code>")


class IconesDaPortaria(SimpleTestCase):
    def test_resultados_usam_icones_do_catalogo(self):
        from portaria.checkin import Resultado
        casos = [Resultado("liberado", "x"), Resultado("meia", "x")] + [
            Resultado("recusado", "x", motivo=m) for m in ("ja_utilizado", "outra_sessao", "outro_evento", "cancelado", "invalido")]
        icones_usados = {r.icone for r in casos}
        self.assertTrue(icones_usados <= set(icones.nomes()), icones_usados)
        self.assertEqual(Resultado("recusado", "x", motivo="outra_sessao").icone, "calendar-x")


class PrecoDoTipoGratuito(SimpleTestCase):
    """Tipo de entrada gratuito sai a R$ 0,00 (decisão do usuário, 30/12/2026); antes valia o preço do ingresso."""

    def test_gratuito_sai_a_zero_e_os_outros_seguem_o_ingresso(self):
        from decimal import Decimal

        from ingressos.models import TipoIngresso
        from pedidos.carrinho import preco

        ingresso = TipoIngresso(preco_inteira=Decimal("50.00"), meia_regra=TipoIngresso.RegraMeia.PERCENTUAL,
                                meia_percentual=Decimal("50"))
        gratuito = TipoEntrada(nome="Criança até 5 anos", regra_preco="gratuito", categoria="crianca")
        inteira = TipoEntrada(nome="Inteira", regra_preco="percentual", percentual_inteira=100, categoria="inteira")
        meia = TipoEntrada(nome="Meia-entrada estudante", regra_preco="percentual", percentual_inteira=50,
                           eh_meia_entrada=True, categoria="estudante")
        self.assertEqual(preco(ingresso, gratuito), Decimal("0.00"))
        self.assertEqual(preco(ingresso, inteira), Decimal("50.00"))
        self.assertEqual(preco(ingresso, meia), Decimal("25.00"))


class ComentarioDeTemplate(SimpleTestCase):
    """{# #} vale numa linha só; em duas, o Django mostra o texto na tela (carrinho, 30/12/2026)."""

    def test_nenhum_comentario_curto_em_mais_de_uma_linha(self):
        quebrados = []
        for arq in Path(settings.BASE_DIR).rglob("templates/**/*.html"):
            for n, linha in enumerate(arq.read_text(encoding="utf-8").splitlines(), 1):
                if linha.count("{#") > linha.count("#}"):
                    quebrados.append(f"{arq.relative_to(settings.BASE_DIR)}:{n}")
        self.assertEqual(quebrados, [], "Use {% comment %} para comentário em várias linhas")
