"""Lote do produtor: duplicar evento (HU-014), modelos de evento (HU-013),
ingresso oculto com código (HU-034) e desempenho do cupom (HU-137)."""
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

from cadastros.models import TextoLegal, VersaoTextoLegal
from comunicacao.models import ComunicacaoAgendada, ModeloEmail
from cupons import desempenho
from cupons.models import Cupom, UsoCupom
from eventos.models import Evento, ModeloEvento, Sessao
from ingressos import servicos as ing
from ingressos.models import TipoIngresso
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from privacidade.models import RegistroAuditoria
from tests.test_compra import Comprador


class ComOculto(Comprador):
    """Evento com um ingresso oculto de código FACLUBE, um e-mail automático e política própria."""

    def setUp(self):
        super().setUp()
        self.oculto = self.ingresso_oculto("FACLUBE")
        ComunicacaoAgendada.objects.create(evento=self.e, modelo=ModeloEmail.objects.first(),
                                           gatilho=ComunicacaoAgendada.Gatilho.DIAS_ANTES, deslocamento=2)
        VersaoTextoLegal.objects.create(tipo=TextoLegal.POLITICA_EVENTO, evento=self.e, versao=1, titulo="Política",
                                        texto="Sem reembolso após 7 dias.", situacao=VersaoTextoLegal.Situacao.PUBLICADA,
                                        publicada_em=timezone.now(), publicada_por=self.adm)
        self.client.force_login(self.adm)

    def ingresso_oculto(self, codigo):
        dados = ing.formulario_do_modelo(self.e, "inteira_meia")
        dados.update(nome="Fã-clube", preco_inteira="60,00", visivel="0", codigo_acesso=codigo)
        leitura = ing.validar(self.e, dados)
        assert leitura.ok, leitura.erros
        return ing.salvar(self.e, leitura)


class Duplicar(ComOculto):
    def test_copia_configuracoes_sem_datas_nem_vendas(self):
        tela = self.client.get(reverse("eventos:duplicar", args=[self.e.pk]))
        self.assertContains(tela, f'value="{self.e.nome} (cópia)"')
        self.assertContains(tela, "2 ingressos")
        r = self.client.post(reverse("eventos:duplicar", args=[self.e.pk]), {"nome": "Festival 2027"})
        novo = Evento.objects.get(nome="Festival 2027")
        self.assertRedirects(r, reverse("eventos:data_e_local", args=[novo.pk]), fetch_redirect_response=False)
        self.assertEqual(novo.status, Evento.Status.RASCUNHO)
        self.assertFalse(Sessao.objects.filter(evento_local__evento=novo).exists())
        self.assertEqual(list(novo.locais.values_list("local_id", "capacidade")), [(self.unifemm.pk, 520)])
        self.assertEqual(novo.imagens.count(), 1)
        self.assertNotEqual(novo.imagens.get().arquivo.name, self.e.imagens.get().arquivo.name)
        tipos = {t.nome: t for t in TipoIngresso.objects.filter(evento=novo)}
        self.assertEqual(set(tipos), {self.tipo.nome, "Fã-clube"})
        self.assertEqual(tipos[self.tipo.nome].preco_inteira, Decimal("80"))
        self.assertEqual(tipos[self.tipo.nome].tipos_entrada.count(), self.tipo.tipos_entrada.count())
        self.assertFalse(tipos["Fã-clube"].visivel)
        self.assertNotEqual(tipos["Fã-clube"].codigo_acesso, "FACLUBE")
        self.assertEqual(ComunicacaoAgendada.objects.filter(evento=novo).count(), 1)
        self.assertTrue(VersaoTextoLegal.objects.filter(evento=novo, situacao="publicada", texto__contains="7 dias").exists())
        self.assertFalse(novo.cupons.exists())
        self.assertTrue(RegistroAuditoria.objects.filter(acao="evento.duplicar", objeto_id=str(novo.pk)).exists())

    def test_nome_obrigatorio(self):
        r = self.client.post(reverse("eventos:duplicar", args=[self.e.pk]), {"nome": " "})
        self.assertContains(r, "Informe o nome do evento")
        self.assertEqual(Evento.objects.count(), 1)

    def test_modelo_guarda_a_foto_e_cria_eventos(self):
        r = self.client.post(reverse("eventos:salvar_modelo", args=[self.e.pk]), {"nome": "Festival anual"})
        self.assertRedirects(r, reverse("eventos:modelos"), fetch_redirect_response=False)
        modelo = ModeloEvento.objects.get()
        self.assertTrue(modelo.dados["imagens"][0]["arquivo"].startswith("modelos/"))
        # Mudar o evento depois não muda o modelo.
        TipoIngresso.objects.filter(pk=self.tipo.pk).update(preco_inteira=Decimal("99"))
        repetido = self.client.post(reverse("eventos:salvar_modelo", args=[self.e.pk]), {"nome": "festival ANUAL"})
        self.assertContains(repetido, "Já existe um modelo com este nome")
        lista = self.client.get(reverse("eventos:modelos"))
        self.assertContains(lista, "Festival anual")
        self.assertContains(lista, reverse("eventos:usar_modelo", args=[modelo.pk]))
        r = self.client.post(reverse("eventos:usar_modelo", args=[modelo.pk]), {"nome": "Festival 2028"})
        novo = Evento.objects.get(nome="Festival 2028")
        self.assertRedirects(r, reverse("eventos:basico", args=[novo.pk]), fetch_redirect_response=False)
        self.assertEqual(TipoIngresso.objects.get(evento=novo, nome=self.tipo.nome).preco_inteira, Decimal("80"))
        self.assertEqual(novo.imagens.count(), 1)
        self.client.post(reverse("eventos:excluir_modelo", args=[modelo.pk]))
        self.assertFalse(ModeloEvento.objects.exists())
        self.assertTrue(Evento.objects.filter(pk=novo.pk).exists())

    def test_link_no_painel_e_na_lista(self):
        self.assertContains(self.client.get(reverse("eventos:painel", args=[self.e.pk])), "Duplicar evento")
        self.assertContains(self.client.get(reverse("eventos:lista")), "Criar a partir de modelo")


class IngressoOculto(ComOculto):
    def setUp(self):
        super().setUp()
        self.client.logout()
        self.ent_oculto = self.oculto.tipos_entrada.get(eh_meia_entrada=False)

    def pagina(self, **params):
        return self.client.get(reverse("pagina_evento", args=[self.e.slug]), params)

    def comprar_oculto(self):
        return self.client.post(reverse("pedidos:adicionar", args=[self.e.slug]), {
            "sessao": self.sessao.pk, f"q-{self.oculto.pk}-{self.ent_oculto.pk}": 1})

    def test_sem_codigo_nao_aparece_nem_compra(self):
        tela = self.pagina()
        self.assertContains(tela, "Tenho um código de acesso")
        self.assertNotContains(tela, f"q-{self.oculto.pk}-")

    def test_codigo_errado_explica(self):
        tela = self.pagina(acesso="OUTRO")
        self.assertContains(tela, "Código não encontrado para este evento")
        self.assertNotContains(tela, f"q-{self.oculto.pk}-")

    def test_link_com_codigo_libera_e_vale_no_carrinho(self):
        tela = self.pagina(acesso=" faclube ")
        self.assertContains(tela, "Código aceito: “Fã-clube” liberado para compra.")
        self.assertContains(tela, f"q-{self.oculto.pk}-{self.ent_oculto.pk}")
        self.assertContains(tela, "Exclusivo")
        r = self.comprar_oculto()
        self.assertRedirects(r, reverse("pedidos:carrinho"), fetch_redirect_response=False)
        carrinho = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(carrinho, "Fã-clube")
        self.assertNotContains(carrinho, "Ingresso indisponível")

    def test_codigo_obrigatorio_unico_e_gerado(self):
        dados = ing.formulario_do_modelo(self.e, "inteira_meia")
        dados.update(nome="Pré-venda", preco_inteira="70,00", visivel="0", codigo_acesso="faclube")
        self.assertEqual(ing.validar(self.e, dados).erros["codigo_acesso"], "Outro ingresso do evento já usa este código")
        dados["codigo_acesso"] = "a b"
        self.assertIn("codigo_acesso", ing.validar(self.e, dados).erros)
        dados["codigo_acesso"] = ""
        leitura = ing.validar(self.e, dados)
        self.assertRegex(leitura.dados["codigo_acesso"], r"^[A-Z2-9]{8}$")
        # Editar sem mexer no campo mantém o código.
        self.assertEqual(ing.validar(self.e, {**dados, "nome": "Fã"}, self.oculto).dados["codigo_acesso"], "FACLUBE")

    def test_post_direto_sem_codigo_recusado(self):
        r = self.comprar_oculto()
        self.assertRedirects(r, reverse("pagina_evento", args=[self.e.slug]), fetch_redirect_response=False)
        self.assertContains(self.client.get(r.url), "Ingresso indisponível")


class Desempenho(Comprador):
    def setUp(self):
        super().setUp()
        self.cupom = Cupom.objects.create(codigo="EXPR10", origem="promocional", tipo_desconto="percentual",
                                          valor_desconto=Decimal("10"), vale_para=Cupom.ValePara.SO_INTEIRA)
        self.cupom.eventos.add(self.e)
        self.parado = Cupom.objects.create(codigo="NINGUEM", origem="promocional", tipo_desconto="percentual",
                                           valor_desconto=Decimal("50"))
        self.parado.eventos.add(self.e)

    def pagar(self, pedido):
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-1", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())

    def test_usos_ingressos_receita_e_desconto(self):
        pedido = self.ate_pagamento(2, 1, codigo="expr10")
        # Antes de pagar: só "aguardando pagamento".
        linha = next(g for g in desempenho.linhas(Evento.objects.all()) if g["rotulo"] == "EXPR10")
        self.assertEqual((linha["usos"], linha["aguardando"]), (0, 2))
        self.pagar(pedido)
        self.assertEqual(UsoCupom.objects.filter(situacao="confirmado").count(), 2)
        linhas = desempenho.linhas(Evento.objects.all())
        self.assertEqual([g["rotulo"] for g in linhas], ["EXPR10", "NINGUEM"])
        g = linhas[0]
        self.assertEqual((g["usos"], g["pedidos"], g["ingressos"], g["receita"], g["desconto"], g["aguardando"]),
                         (2, 1, 2, Decimal("144"), Decimal("16"), 0))
        self.assertEqual(g["desconto_pct"], 10)
        self.client.force_login(self.adm)
        tela = self.client.get(reverse("cupons:desempenho"))
        self.assertContains(tela, "R$ 144,00")
        self.assertContains(tela, "R$ 16,00")
        csv = self.client.get(reverse("cupons:desempenho"), {"exportar": "csv"}).content.decode()
        self.assertIn("EXPR10;Promocional;1;", csv)
        self.assertIn(";2;1;2;144,00;16,00;10;0", csv)
        self.assertContains(self.client.get(reverse("cupons:lista")), reverse("cupons:desempenho"))

    def test_filtro_de_evento_e_permissao(self):
        self.client.force_login(self.comprador())
        self.assertEqual(self.client.get(reverse("cupons:desempenho")).status_code, 403)
