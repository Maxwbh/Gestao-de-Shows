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
        self.assertIn('<p class="part-barra-info"><span data-barra-prog>2 ingressos</span> · '
                      '<span data-barra-prazo>Reserva até <strong>', html)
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
        self.assertIn('valido(f) && !f.querySelector("[aria-invalid=true]") && !f.contains(document.activeElement)', js)
        self.assertIn('"Corrigir " + rotulo(ruim).toLowerCase()', js)
        self.assertIn('"Editar " + rotulo(f).toLowerCase()', js)
        self.assertIn("[data-barra-prog]", js)
        # 3ª revisão de UX: e-mail como o validate_email do Django e reserva vencida conferida no servidor.
        self.assertIn("function emailValido(e)", js)
        self.assertIn('"Verificar disponibilidade"', js)
        self.assertIn('addEventListener("visibilitychange"', js)


class Administracao(SimpleTestCase):
    """Telas longas da administração no celular (mesma avaliação)."""

    def test_salvar_fixo_e_aviso_de_alteracoes_na_produtora_e_regras(self):
        for nome in ("produtora.html", "regras_venda.html"):
            html = (RAIZ / "configuracoes" / "templates" / "configuracoes" / nome).read_text(encoding="utf-8")
            self.assertIn("data-alteracoes>", html, nome)
            barra = '<div class="acoes acoes-fixas"><span class="pendente" data-pendente hidden>Alterações não salvas</span>'
            self.assertIn(barra, html, nome)
        js = (RAIZ / "static" / "painel.js").read_text(encoding="utf-8")
        self.assertIn('document.querySelectorAll("form[data-alteracoes]")', js)
        self.assertIn('window.addEventListener("beforeunload"', js)

    def test_topo_do_evento_nao_fica_fixo_no_celular(self):
        css = (RAIZ / "static" / "app.css").read_text(encoding="utf-8")
        self.assertIn("@media (max-width: 720px) {\n  .evento-topo { position: static; }", css)


class RecebimentosNoCelular(SimpleTestCase):
    """Recebimentos a 360 px: a tabela de 7 colunas escondia valor e situação."""

    def test_cada_pedido_vira_cartao_com_link_para_a_ficha(self):
        html = (RAIZ / "financeiro" / "templates" / "financeiro" / "recebimentos.html").read_text(encoding="utf-8")
        self.assertIn("{% url 'cadastros:cliente' li.pedido.comprador_id %}#pedido-{{ li.numero }}", html)
        for col in ("col-pedido", "col-comprador", "col-cpf", "col-meio", "col-data", "col-valor", "col-situacao"):
            self.assertIn(col, html)
        css = (RAIZ / "static" / "app.css").read_text(encoding="utf-8")
        self.assertIn('grid-template-areas: "pedido valor" "comprador situacao" "meio data" "cpf cpf";', css)
        self.assertIn(".indicadores-financeiro .indicador-destaque { order: -1; }", css)


class KitsNoCelular(SimpleTestCase):
    """Kits do evento a 360 px: indicadores em lista, filtros numa linha e busca com o botão ao lado."""

    def test_classes_e_css(self):
        html = (RAIZ / "kits" / "templates" / "kits" / "lista.html").read_text(encoding="utf-8")
        self.assertIn('<div class="indicadores indicadores-kits">', html)
        self.assertIn('<nav class="chips-sessao chips-rolam"', html)
        css = (RAIZ / "static" / "app.css").read_text(encoding="utf-8")
        self.assertIn(".indicadores.indicadores-kits { grid-template-columns: 1fr;", css)
        self.assertIn(".chips-rolam { display: flex; gap: 8px; flex-wrap: nowrap; overflow-x: auto;", css)
        self.assertIn(".busca-cupom-form { flex-wrap: nowrap; }", css)


class NovoKitNoCelular(SimpleTestCase):
    """Novo kit a 360 px: cabeçalho sem cartão, campos curtos lado a lado, barra que some no resumo."""

    def test_template_js_e_css(self):
        html = (RAIZ / "kits" / "templates" / "kits" / "form.html").read_text(encoding="utf-8")
        self.assertIn('<header class="cartao-secao kit-cabecalho">', html)
        self.assertIn('<td class="kit-cupom-paga">', html)
        js = (RAIZ / "static" / "kit_form.js").read_text(encoding="utf-8")
        self.assertIn('barra.classList.toggle("kit-barra-oculta", es[0].isIntersecting);', js)
        css = (RAIZ / "static" / "app.css").read_text(encoding="utf-8")
        self.assertIn(".kit-item-campos > .campo-tipo-desconto { order: -1; grid-column: 1 / -1; }", css)
        self.assertIn(".kit-barra { position: fixed; left: 0; right: 0; bottom: 0;", css)
        self.assertIn(".kit-tabela-cupons thead { display: none; }", css)


class Revisao31(SimpleTestCase):
    """3.1ª revisão de UX: cópia do Pix honesta, Pix antes do resumo, rascunho com permissão e barra do kit."""

    def ler(self, *partes):
        return (RAIZ.joinpath(*partes)).read_text(encoding="utf-8")

    def test_copia_so_confirma_o_que_deu_certo(self):
        js = self.ler("static", "compra.js")
        self.assertNotIn(".finally(", js)  # antes, "Código copiado" saía mesmo com a cópia recusada
        self.assertIn('return document.execCommand("copy")', js)
        self.assertIn("Não foi possível copiar. Toque e segure ", js)
        self.assertIn('aviso.setAttribute("role", "status")', js)

    def test_pix_copiar_antes_do_qr_e_sem_redesenhar(self):
        pix = self.ler("pedidos", "templates", "pedidos", "_pix.html")
        self.assertLess(pix.index("data-copiar"), pix.index('class="qr-pix"'))
        self.assertIn('hx-swap="none"', pix)
        # {# … #} de várias linhas não é comentário no Django: aparecia na tela do Pix.
        self.assertFalse([linha for linha in pix.splitlines() if "{#" in linha and "#}" not in linha])
        css = self.ler("static", "app.css")
        self.assertIn(".compra-grade.pagar-primeiro > .pagar { order: -1; }", css)
        for p in (("pedidos", "templates", "pedidos", "pagamento.html"), ("kits", "templates", "kits", "pedido.html")):
            self.assertIn("pagar-primeiro", self.ler(*p))

    def test_rascunho_preso_a_conta_e_aos_ingressos_e_so_com_permissao(self):
        js = self.ler("static", "participantes.js")
        self.assertIn("guardado.conta === reserva.dataset.conta", js)
        self.assertIn("p.chave === assinatura(fichas[k])", js)
        self.assertIn("Usar participantes anteriores", js)
        self.assertIn("var VALIDADE_RASCUNHO = 30 * 60 * 1000;", js)
        html = self.ler("pedidos", "templates", "pedidos", "participantes.html")
        self.assertIn('data-entrada="{{ i.tipo_entrada_id }}" data-tipo="{{ i.tipo_ingresso_id }}"', html)
        self.assertIn('data-conta="{{ request.user.pk }}"', html)

    def test_kit_com_barra_e_aceite(self):
        html = self.ler("kits", "templates", "kits", "comprar.html")
        self.assertIn('<div class="linha-botoes kit-compra-barra">', html)
        self.assertIn("kit_compra.js", html)
        self.assertIn("Marque o aceite das regras do kit para continuar.", self.ler("static", "kit_compra.js"))

    def test_nenhum_template_com_comentario_de_varias_linhas(self):
        """{# … #} só vale numa linha; quebrado em várias, o texto aparece na página (achado no Pix, 3.1ª revisão)."""
        quebrados = []
        for arquivo in RAIZ.glob("**/templates/**/*.html"):
            for n, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
                if "{#" in linha and "#}" not in linha.split("{#", 1)[1]:
                    quebrados.append(f"{arquivo.relative_to(RAIZ)}:{n}")
        self.assertEqual(quebrados, [])

    def test_mais_e_menos_da_quantidade_com_44_px(self):
        self.assertIn(".quadro-compra .passo { width: 44px; height: 44px;", self.ler("static", "app.css"))
