"""Página do evento (HU-042, B02): total, quantidade, política, local com mapa, produtor e formas de pagamento."""
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from cadastros.models import Local, TextoLegal, VersaoTextoLegal
from configuracoes import conta
from configuracoes.models import ContaRecebimento, Produtora
from eventos import publicacao
from eventos.models import JanelaVenda
from tests.test_compra import Comprador


class Parcelamento(Comprador):
    def test_so_o_maior_numero_de_parcelas(self):
        self.assertEqual(conta.texto_parcelamento(12), "em até 12x")
        self.assertEqual(conta.texto_parcelamento(6), "em até 6x")
        self.assertEqual(conta.texto_parcelamento(1), "à vista")

    def test_meios_vem_do_cadastro_por_venda(self):
        c = ContaRecebimento(banco="c6", ingressos_pix=True, ingressos_cartao=True, ingressos_boleto=True,
                             kits_pix=True, kits_cartao=False, cartao_parcelas_max=10, cartao_sem_juros_ate=6)
        self.assertEqual(conta.pagamento_da_venda(c), {"meios": ["Pix", "Cartão de crédito", "Boleto"],
                                                        "parcelamento": "em até 10x"})
        self.assertEqual(conta.pagamento_da_venda(c, "kits"), {"meios": ["Pix"], "parcelamento": ""})
        self.assertIsNone(conta.pagamento_da_venda(None))


class Pagina(Comprador):
    def abrir(self):
        return self.client.get(reverse("pagina_evento", args=[self.e.slug]))

    def test_formas_de_pagamento_do_cadastro(self):
        r = self.abrir()
        self.assertContains(r, "Formas de pagamento")
        self.assertNotContains(r, "Cartão de crédito")
        ContaRecebimento.objects.update(banco="c6", ingressos_cartao=True, cartao_parcelas_max=12, cartao_sem_juros_ate=6)
        r = self.abrir()
        self.assertContains(r, "Cartão de crédito em até 12x")
        self.assertNotContains(r, "sem juros")
        self.assertContains(r, 'data-parcelas="em até 12x"')

    def test_total_e_quantidade_preparados_para_o_script(self):
        r = self.abrir()
        self.assertContains(r, 'id="total-compra" hidden')
        self.assertContains(r, 'data-preco="80.00"')
        self.assertContains(r, "pagina.js")

    def test_politica_local_com_mapa_e_produtor(self):
        VersaoTextoLegal.objects.create(tipo=TextoLegal.POLITICA_EVENTO, versao=1, titulo="Política", situacao="publicada",
                                        texto="Cancelamento até 7 dias após a compra.")
        Produtora.objects.create(razao_social="Escola Expressar Ltda.", nome_fantasia="Expressar Sete Lagoas",
                                 cnpj="12345678000195", email_contato="contato@expressar.test", cidade="Sete Lagoas", uf="MG")
        r = self.abrir()
        self.assertContains(r, "Ver política de cancelamento")
        self.assertContains(r, "Cancelamento até 7 dias após a compra.")
        self.assertContains(r, "https://www.google.com/maps/search/?api=1&amp;query=UNIFEMM")
        self.assertContains(r, "Ver no mapa")
        self.assertContains(r, "Sobre o produtor")
        self.assertContains(r, "Expressar Sete Lagoas")
        self.assertContains(r, "mailto:contato@expressar.test")

    def test_informacoes_do_local_para_o_publico(self):
        """Acessibilidade, estacionamento e observações do cadastro do local, só quando preenchidos."""
        r = self.abrir()
        self.assertNotContains(r, 'class="local-info"')
        Local.objects.filter(pk=self.unifemm.pk).update(tem_rampa=True, tem_banheiro_adaptado=True,
                                                        estacionamento="Gratuito no campus", observacoes="Entrada pela portaria 2.")
        r = self.abrir()
        self.assertContains(r, "<dt>Acessibilidade</dt><dd>Rampa de acesso · Banheiro adaptado</dd>", html=False)
        self.assertContains(r, "<dt>Estacionamento</dt><dd>Gratuito no campus</dd>")
        self.assertContains(r, "<dt>Observações</dt><dd>Entrada pela portaria 2.</dd>")
        Local.objects.filter(pk=self.unifemm.pk).update(tem_rampa=False, estacionamento="", observacoes="")
        r = self.abrir()
        self.assertContains(r, "<dt>Acessibilidade</dt><dd>Banheiro adaptado</dd>")
        self.assertNotContains(r, "<dt>Estacionamento</dt>")

    def test_previa_mostra_as_mesmas_informacoes(self):
        self.client.force_login(self.adm)
        r = self.client.get(reverse("eventos:previa", args=[self.e.pk]))
        self.assertContains(r, "Ver no mapa")
        self.assertContains(r, "Formas de pagamento")


class VendasAte(Comprador):
    """'Vendas até' em cada sessão quando a venda tem data de fim antes do início."""

    def pagina(self):
        return self.client.get(reverse("pagina_evento", args=[self.e.slug]))

    def janela(self, **campos):
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS).update(**campos)

    def test_janela_por_data_com_fim(self):
        fim = self.sessao.inicio - timedelta(days=1)
        self.janela(modo="por_data", estado_manual="", inicio=timezone.now() - timedelta(days=1), fim=fim)
        r = self.pagina()
        self.assertContains(r, f"Vendas até {publicacao._dmh(fim, self.e)}")
        self.assertContains(r, 'name="sessao"')

    def test_sem_fim_ou_manual_nao_mostra(self):
        self.assertNotContains(self.pagina(), "Vendas até")
        self.janela(fim=self.sessao.inicio - timedelta(days=1))  # ainda aberta manualmente
        self.assertNotContains(self.pagina(), "Vendas até")

    def test_periodo_do_ingresso_vale_e_fim_depois_da_sessao_nao_mostra(self):
        fim = self.sessao.inicio - timedelta(hours=3)
        type(self.tipo).objects.filter(pk=self.tipo.pk).update(venda_inicio=timezone.now() - timedelta(days=1), venda_fim=fim)
        self.assertContains(self.pagina(), f"Vendas até {publicacao._dmh(fim, self.e)}")
        type(self.tipo).objects.filter(pk=self.tipo.pk).update(venda_fim=self.sessao.inicio + timedelta(hours=1))
        self.assertNotContains(self.pagina(), "Vendas até")


class FaleComAProdutora(Comprador):
    """HU-116: Fale com a produtora pelo WhatsApp, com o Telefone/WhatsApp do cadastro."""

    def produtora(self, telefone):
        Produtora.objects.update_or_create(id=1, defaults={
            "razao_social": "Escola Expressar Ltda.", "nome_fantasia": "Expressar Sete Lagoas", "cnpj": "12345678000195",
            "email_contato": "contato@expressar.test", "telefone": telefone})

    def test_link_com_mensagem_e_pagina(self):
        self.produtora("(31) 98765-4321")
        r = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        self.assertContains(r, "Fale com a produtora pelo WhatsApp")
        self.assertContains(r, 'href="https://wa.me/5531987654321?text=Ol%C3%A1%21%20Tenho%20uma%20d%C3%BAvida%20sobre%20o%20evento%20')
        self.assertContains(r, f"/e/{self.e.slug}/\"")

    def test_sem_numero_valido_nao_mostra(self):
        self.produtora("")
        self.assertNotContains(self.client.get(reverse("pagina_evento", args=[self.e.slug])), "wa.me")
        self.produtora("1234")
        self.assertNotContains(self.client.get(reverse("pagina_evento", args=[self.e.slug])), "wa.me")

    def test_normaliza_o_numero(self):
        from configuracoes.servicos import link_whatsapp
        self.assertEqual(link_whatsapp("+55 (31) 3771-0000"), "https://wa.me/553137710000")
        self.assertEqual(link_whatsapp("031 98765-4321"), "https://wa.me/5531987654321")
        self.assertEqual(link_whatsapp("3771-0000"), "")


class CarrosselDeImagens(Comprador):
    """Galeria de divulgação (30/12/2026): destaque, miniaturas de todas as imagens, troca automática com pausa
    e tela cheia. Sem JS, trilho que desliza e links #foto-N; controles de JS começam escondidos."""

    def imagens(self, n):
        from eventos.models import ImagemEvento
        ImagemEvento.objects.filter(evento=self.e).delete()
        for k in range(n):
            ImagemEvento.objects.create(evento=self.e, arquivo=f"eventos/foto{k}.webp", ordem=k, texto_alternativo=f"Foto {k}")
        return self.client.get(reverse("pagina_evento", args=[self.e.slug]))

    def test_varias_imagens_com_miniaturas_de_todas(self):
        r = self.imagens(3)
        self.assertContains(r, 'data-carrossel-imagens data-intervalo="5000"', html=False)
        self.assertContains(r, "/static/carrossel.js")
        html = r.content.decode()
        mini = html[html.index('class="galeria-miniaturas"'):]
        mini = mini[:mini.index("</nav>")]
        self.assertEqual(mini.count("<img "), 3)  # todas as imagens à vista
        self.assertIn('href="#foto-1" aria-label="Imagem 1" aria-current="true"', mini)
        # A capa carrega na hora; as outras (e as miniaturas) sob demanda.
        self.assertIn('alt="Foto 0" draggable="false">', html)
        self.assertEqual(html.count('loading="lazy"'), 2 + 3)
        # Pausa, contador, setas e tela cheia só aparecem com JS.
        for trecho in ('class="galeria-controles" hidden', 'data-pausa aria-pressed="false"',
                       'data-ampliar aria-label="Ver imagens em tela cheia" hidden',
                       'class="galeria-seta galeria-prox" data-ir="1" aria-label="Próxima imagem" hidden'):
            self.assertIn(trecho, html)
        self.assertIn('<span class="galeria-contador" aria-hidden="true"><b>1</b> / 3</span>', html)

    def test_uma_imagem_sem_controles(self):
        r = self.imagens(1)
        self.assertNotContains(r, "data-carrossel-imagens")
        self.assertNotContains(r, 'class="galeria-miniaturas"')
        self.assertNotContains(r, "data-pausa")


class CabecalhoModerno(Comprador):
    """Sobretítulo, pílulas de data e local, sessões em cartões e barra de compra no celular (30/12/2026)."""

    def test_pilulas_sessoes_e_barra(self):
        r = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        html = r.content.decode()
        self.assertIn('class="evento-sobretitulo"', html)
        self.assertNotIn("CategoriaEvento object", html)
        self.assertNotIn(">Base ·", html)  # a categoria padrão não aparece para o público
        self.assertIn('class="evento-pilulas"', html)
        self.assertIn('href="#local-titulo"', html)
        self.assertIn('class="sessao-selo"', html)
        self.assertIn("data-barra-compra hidden", html)
        self.assertNotIn("{#", html)
