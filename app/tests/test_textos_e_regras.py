"""Regras de venda (HU-112), políticas e textos com versões (HU-172) e política do evento (HU-019)."""
from django.urls import reverse
from django.utils import timezone

from cadastros import textos
from cadastros.models import TextoLegal, VersaoTextoLegal
from configuracoes.models import RegrasVenda
from contas.models import Perfil
from ingressos import servicos as ing
from pedidos.models import AceitePolitica
from privacidade.models import RegistroAuditoria
from tests.test_compra import Comprador
from tests.test_eventos import membro

POL = TextoLegal.POLITICA_EVENTO
REGRAS = {"reserva_minutos": "10", "prazo_pagamento_minutos": "30", "limite_ingressos_por_pedido": "4",
          "prazo_arrependimento_dias": "10", "cancelamento_ate_horas_antes": "24",
          "correcoes_por_ingresso": "1", "correcao_ate_horas_antes": "24"}


class Regras(Comprador):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.adm)
        self.url = reverse("configuracoes:regras_venda")

    def test_salvar_audita_e_vale_para_pedido_novo(self):
        tela = self.client.get(self.url)
        self.assertContains(tela, "Regras de venda")
        self.assertContains(tela, "pode mudar no evento")  # na ajuda ⓘ (MS-UX05)
        r = self.client.post(self.url, REGRAS, follow=True)
        self.assertContains(r, "Regras de venda salvas. Valem para os pedidos novos.")
        regras = RegrasVenda.objects.get(pk=1)
        self.assertEqual((regras.reserva_minutos, regras.prazo_pagamento_minutos, regras.limite_ingressos_por_pedido,
                          regras.prazo_arrependimento_dias, regras.cancelamento_ate_horas_antes), (10, 30, 4, 10, 24))
        log = RegistroAuditoria.objects.get(acao="regras_venda.alterar")
        self.assertEqual(log.depois["reserva_minutos"], 10)
        self.assertEqual(log.antes["reserva_minutos"], 5)
        # Ingresso novo herda o limite; a reserva do carrinho passa a durar 10 minutos.
        self.assertEqual(ing.formulario_vazio(self.e)["limite_por_pedido"], "4")
        self.assertContains(self.client.post(self.url, REGRAS, follow=True), "Nada mudou.")
        self.assertEqual(RegistroAuditoria.objects.filter(acao="regras_venda.alterar").count(), 1)

    def test_arrependimento_nunca_menos_que_7_dias(self):
        r = self.client.post(self.url, {**REGRAS, "prazo_arrependimento_dias": "5", "reserva_minutos": "7",
                                        "limite_ingressos_por_pedido": "0"})
        self.assertContains(r, "No mínimo 7 dias (CDC art. 49).")
        self.assertContains(r, "Escolha 5, 10, 15 ou 30 minutos.")
        self.assertContains(r, "De 1 a 20 ingressos.")
        self.assertEqual(RegrasVenda.objects.get_or_create(pk=1)[0].prazo_arrependimento_dias, 7)

    def test_correcao_dos_participantes(self):  # HU-061
        self.assertContains(self.client.get(self.url), "Correções por ingresso")
        r = self.client.post(self.url, {**REGRAS, "correcoes_por_ingresso": "9", "correcao_ate_horas_antes": "999"})
        self.assertContains(r, "De 0 a 5 correções.")
        self.assertContains(r, "De 0 a 720 horas.")
        self.client.post(self.url, {**REGRAS, "correcoes_por_ingresso": "2", "correcao_ate_horas_antes": "48"})
        regras = RegrasVenda.objects.get(pk=1)
        self.assertEqual((regras.correcoes_por_ingresso, regras.correcao_ate_horas_antes), (2, 48))

    def test_so_o_administrador(self):
        self.client.force_login(membro("paulo@expressar.test", Perfil.PRODUTOR))
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.get(reverse("configuracoes:texto", args=["termos"])).status_code, 403)


class Textos(Comprador):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.adm)
        self.url = reverse("configuracoes:texto", args=["politica"])

    def test_rascunho_previa_publicar_com_confirmacao_e_historico(self):
        v1 = textos.novo_rascunho(POL, self.adm)
        textos.publicar(v1, self.adm, timezone.now())
        self.client.post(self.url, {"acao": "criar-rascunho"})
        v2 = VersaoTextoLegal.objects.get(tipo=POL, evento=None, versao=2)
        self.assertEqual((v2.situacao, v2.texto), ("rascunho", v1.texto))
        novo = v1.texto + "\n\nPortões abrem 1 hora antes."
        r = self.client.post(self.url, {"acao": "previa", "titulo": "Política v2", "texto": novo})
        self.assertContains(r, "Prévia: como o comprador vai ler")
        self.assertContains(r, "Portões abrem 1 hora antes.")
        r = self.client.post(self.url, {"acao": "publicar", "titulo": "Política v2", "texto": novo})
        self.assertContains(r, "Sim, substituir a versão vigente")
        v1.refresh_from_db()
        self.assertEqual(v1.situacao, "publicada")
        r = self.client.post(self.url, {"acao": "publicar", "confirmar": "1", "titulo": "Política v2", "texto": novo}, follow=True)
        self.assertContains(r, "Versão 2 publicada. A anterior ficou no histórico.")
        v1.refresh_from_db()
        v2.refresh_from_db()
        self.assertEqual((v1.situacao, v2.situacao, v2.publicada_por), ("substituida", "publicada", self.adm))
        self.assertContains(r, "Substituída")
        self.assertContains(self.client.get(self.url, {"versao": v1.pk}), "Somente leitura.")
        self.assertEqual(RegistroAuditoria.objects.filter(acao="texto.publicar").count(), 2)

    def test_politica_exige_7_dias_e_publicada_nao_muda(self):
        r = textos.novo_rascunho(POL, self.adm)
        tela = self.client.post(self.url, {"acao": "salvar", "titulo": "Política", "texto": "Sem reembolso."})
        self.assertContains(tela, "arrependimento de 7 dias")
        textos.publicar(r, self.adm, timezone.now())
        with self.assertRaises(textos.TextoRecusado):
            textos.salvar(r, "Outro", "Até 7 dias.", self.adm)

    def test_descartar_mantem_a_vigente(self):
        self.client.post(reverse("configuracoes:texto", args=["termos"]), {"acao": "criar-rascunho"})
        self.assertTrue(textos.rascunho(TextoLegal.TERMOS_DE_USO))
        r = self.client.post(reverse("configuracoes:texto", args=["termos"]), {"acao": "descartar"}, follow=True)
        self.assertContains(r, "Rascunho descartado.")
        self.assertFalse(VersaoTextoLegal.objects.filter(tipo=TextoLegal.TERMOS_DE_USO).exists())

    def test_paginas_publicas_e_link_no_cadastro(self):
        v = textos.novo_rascunho(TextoLegal.TERMOS_DE_USO, self.adm)
        textos.salvar(v, "Termos de Uso", "Primeira cláusula.", self.adm)
        textos.publicar(v, self.adm, timezone.now())
        self.client.logout()
        self.assertContains(self.client.get("/termos/"), "Primeira cláusula.")
        self.assertContains(self.client.get("/privacidade/"), "ainda não foi publicado")
        self.assertContains(self.client.get(reverse("criar_conta")), 'href="/termos/"')
        self.assertContains(self.client.get(reverse("configuracoes:textos"), follow=True), "Entrar")


class PoliticaDoEvento(Comprador):
    def setUp(self):
        super().setUp()
        self.padrao = textos.novo_rascunho(POL, self.adm)
        textos.publicar(self.padrao, self.adm, timezone.now())
        self.url = reverse("eventos:politica", args=[self.e.pk])

    def test_texto_proprio_vale_na_pagina_e_no_aceite(self):
        self.client.force_login(self.adm)
        r = self.client.post(self.url, {"acao": "usar-propria"}, follow=True)
        self.assertContains(r, "Publique o texto próprio antes de usá-lo no evento.")
        self.client.post(self.url, {"acao": "criar-rascunho"})
        propria = textos.rascunho(POL, self.e)
        self.assertEqual(propria.texto, self.padrao.texto)
        texto = "Até 7 dias depois da compra. Sem estacionamento no local."
        self.client.post(self.url, {"acao": "publicar", "confirmar": "1", "titulo": "Política do festival", "texto": texto})
        self.client.post(self.url, {"acao": "usar-propria"})
        self.e.refresh_from_db()
        self.assertFalse(self.e.usa_politica_padrao)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="evento.politica").exists())
        self.assertContains(self.client.get(reverse("pagina_evento", args=[self.e.slug])), "Sem estacionamento no local.")
        # O comprador aceita a versão própria e o pedido guarda qual foi.
        self.client.force_login(self.comprador())
        self.adicionar(1, 0)
        _, pedido = self.continuar()
        item = pedido.itens.first()
        self.client.post(reverse("pedidos:participantes", args=[pedido.numero]), {
            f"nome-{item.pk}": "Maria Souza", f"email-{item.pk}": "maria@exemplo.test", f"politica-{propria.pk}": "1"})
        self.assertEqual(AceitePolitica.objects.get(pedido=pedido).versao, propria)
        # A padrão da produtora não mudou.
        self.padrao.refresh_from_db()
        self.assertEqual(self.padrao.situacao, "publicada")
