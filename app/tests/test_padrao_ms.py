"""Padrão de interface M&S (MS-UX01 a 10): ajuda ⓘ no lugar dos comentários permanentes, seções
recolhidas quando a conta já está pronta, resultado no lugar da explicação e alcance total explícito."""
import re

from django.template import Context, Template
from django.test import SimpleTestCase
from django.urls import reverse

from configuracoes.models import ContaRecebimento
from tests.test_equipe import ComEquipe
from tests.test_eventos import Base
from tests.test_ingressos import ComSessoes


class AjudaContextual(SimpleTestCase):
    def test_botao_abre_o_texto_em_popover_acessivel(self):
        modelo = '{% load ajuda %}{% ajuda "ajuda-prazo" "Prazo de pagamento" %} Depois do prazo, <b>expira</b>. {% endajuda %}'
        html = Template(modelo).render(Context())
        self.assertIn('<button type="button" class="ajuda-botao" popovertarget="ajuda-prazo" aria-controls="ajuda-prazo"', html)
        self.assertIn('aria-expanded="false" data-ajuda aria-label="Ajuda: Prazo de pagamento"', html)
        self.assertIn('<span class="ajuda-texto" id="ajuda-prazo" popover role="tooltip">Depois do prazo, <b>expira</b>.</span>', html)

    def test_rotulo_e_escapado(self):
        html = Template('{% load ajuda %}{% ajuda "a" rotulo %}x{% endajuda %}').render(Context({"rotulo": '"><script>'}))
        self.assertNotIn("<script>", html)


def sem_comentario_permanente(teste, html):
    """Nenhum parágrafo de apoio dentro de um campo: a explicação fica no ⓘ (MS-UX02)."""
    teste.assertEqual(re.findall(r'<(?:small|p) class="apoio"[^>]*>[^<]{60,}', html), [])


class TelasSemComentarios(Base):
    def setUp(self):
        self.client.force_login(self.adm)

    def test_regras_de_venda_com_unidade_no_rotulo_e_ajuda(self):
        html = self.client.get(reverse("configuracoes:regras_venda")).content.decode()
        for rotulo in ("Reserva do carrinho (min)", "Prazo de pagamento (min)", "Ingressos por pedido",
                       "Prazo de arrependimento (dias)", "Reembolso automático (horas)", "Correção até (horas)"):
            self.assertIn(rotulo, html)
        self.assertIn("Estas configurações valem para os pedidos novos.", html)
        self.assertEqual(html.count("data-ajuda"), 8)
        self.assertIn('aria-describedby="ajuda-prazo_pagamento_minutos"', html)
        sem_comentario_permanente(self, html)

    def test_produtora_e_local_sem_comentarios_permanentes(self):
        for url in (reverse("configuracoes:produtora"), reverse("cadastros:novo_local")):
            html = self.client.get(url).content.decode()
            self.assertIn("data-ajuda", html)
            sem_comentario_permanente(self, html)

    def test_sem_termos_internos_para_o_operador(self):
        for url in (reverse("configuracoes:conta_recebimento"), reverse("financeiro:recebimentos"),
                    reverse("financeiro:reembolsos"), reverse("financeiro:conciliacao")):
            html = self.client.get(url).content.decode()
            self.assertNotIn("Cobranca-API", html, url)
            self.assertNotIn("Release 2", html, url)


class ContaRecebimentoCompacta(Base):
    def setUp(self):
        self.client.force_login(self.adm)
        self.url = reverse("configuracoes:conta_recebimento")

    def test_sem_conta_as_secoes_vem_abertas(self):
        html = self.client.get(self.url).content.decode()
        self.assertEqual(html.count('<details class="secao-recolhivel" open>'), 4)  # avançadas fechadas
        self.assertNotIn("Testar conexão</h2>", html.split("<form")[0])

    def test_conectada_mostra_o_resumo_e_o_teste_primeiro(self):
        ContaRecebimento.objects.create(agencia="0001", conta="1234567-8", convenio="229385", chave_pix="pix@expressar.test",
                                        situacao="conectada", token_cobranca_api="tok", kits_pix=True, ingressos_pix=True)
        html = self.client.get(self.url).content.decode()
        self.assertNotIn('<details class="secao-recolhivel" open>', html)
        self.assertIn("C6 Bank · agência 0001 · conta 1234567-8", html)
        self.assertIn("Kits: Pix · Ingressos: Pix", html)
        self.assertLess(html.index('value="testar"'), html.index('id="form-conta"'))

    def test_com_erro_abre_tudo(self):
        ContaRecebimento.objects.create(agencia="0001", conta="1", convenio="2", chave_pix="p", situacao="conectada",
                                        token_cobranca_api="tok", kits_pix=True, ingressos_pix=True)
        r = self.client.post(self.url, {"acao": "salvar", "banco": "c6", "agencia": "", "senha_atual": "errada"})
        self.assertIn('<details class="secao-recolhivel" open>', r.content.decode())


class IngressoMostraResultado(ComSessoes):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.adm)

    def post(self, **dados):
        return self.client.post(reverse("eventos:ingresso", args=[self.e.pk]), dados)

    def test_selo_gratuito_e_campos_condicionais(self):
        html = self.post(acao="modelo-gratuito").content.decode()
        self.assertRegex(html, r'data-selo-gratuito\s*>Gratuito')  # preço 0,00: selo visível sem JS
        self.assertIn("data-periodo-datas", html)
        self.assertIn("data-codigo-acesso", html)
        self.assertIn("Mais opções · descrição, meia, limite, período e visibilidade", html)
        sem_comentario_permanente(self, html.split('id="resumo-titulo"')[0])

    def test_preco_pago_esconde_o_selo(self):
        html = self.post(acao="modelo-inteira_meia").content.decode()
        self.assertIn("data-selo-gratuito hidden", html)


class AlcanceDoUsuario(ComEquipe):
    def test_perfil_de_sistema_avisa_que_ve_todos_os_espetaculos(self):
        r = self.cadastrar(email="", perfis=["produtor"], linha=[], portaria=[])
        self.assertContains(r, "Este usuário terá acesso a todos os espetáculos da produtora.")
        self.assertNotContains(r, "data-alcance-total hidden")
        r = self.client.get(reverse("configuracoes:equipe_novo"))
        self.assertContains(r, "data-alcance-total hidden")
