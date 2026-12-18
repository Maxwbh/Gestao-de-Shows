"""Marco 1, assistente etapa 3 Ingresso (HU-030, 032, 144, 171)."""
from datetime import date, time
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from cadastros.models import TipoEntrada
from eventos import servicos as ev
from eventos.servicos import SessaoInformada
from ingressos import servicos as ing
from ingressos.models import EstoqueSessao, TipoIngresso
from tests.test_eventos import AGORA, Base


def meias():
    return [str(t.pk) for t in ing.tipos_de_meia()]


class ComSessoes(Base):
    def setUp(self):
        self.e = self.evento()
        r = ev.salvar_data_e_local(
            self.e,
            [SessaoInformada(date(2026, 12, 19), time(16, 30), self.unifemm.pk),
             SessaoInformada(date(2026, 12, 20), time(16, 30), self.sede.pk)],
            {self.unifemm.pk: 520, self.sede.pk: 100},
            AGORA,
        )
        assert r.ok, r.erros

    def form(self, **kw):
        dados = ing.formulario_do_modelo(self.e, "inteira_meia")
        dados.update(preco_inteira="80,00")
        dados.update(kw)
        if dados.get("tem_meia") is False:
            dados["tem_meia"] = ""
        return dados


class TiposDeEntradaIniciais(TestCase):
    def test_instalacao_cria_inteira_e_meias_de_exemplo(self):
        self.assertTrue(TipoEntrada.objects.filter(nome="Inteira", eh_meia_entrada=False).exists())
        idoso = TipoEntrada.objects.get(nome="Meia-entrada idoso (60+)")
        self.assertFalse(idoso.conta_no_maximo_meias)  # HU-032, HU-171
        self.assertEqual(ing.tipos_de_meia().count(), 4)


class Dinheiro(TestCase):
    def test_ler_e_escrever(self):
        self.assertEqual(ing.ler_dinheiro("80,00"), Decimal("80.00"))
        self.assertEqual(ing.ler_dinheiro("1.234,5"), Decimal("1234.50"))
        self.assertEqual(ing.ler_dinheiro("R$ 40"), Decimal("40.00"))
        self.assertIsNone(ing.ler_dinheiro("oitenta"))
        self.assertEqual(ing.dinheiro(Decimal("1234.5")), "1.234,50")

    def test_preco_da_meia(self):
        self.assertEqual(ing.preco_da_meia(Decimal("80"), "percentual", Decimal(50), None), Decimal("40.00"))
        self.assertEqual(ing.preco_da_meia(Decimal("75"), "percentual", Decimal(50), None), Decimal("37.50"))
        self.assertEqual(ing.preco_da_meia(Decimal("80"), "valor_fixo", None, Decimal("30")), Decimal("30"))


class Modelos(ComSessoes):
    def test_inteira_meia_vem_com_meia_ligada_50_por_cento_sem_limite(self):
        d = ing.formulario_do_modelo(self.e, "inteira_meia")
        self.assertTrue(d["tem_meia"])
        self.assertEqual((d["meia_percentual"], d["max_meias_por_sessao"]), ("50", ""))
        self.assertEqual(sorted(d["tipos_meia"]), sorted(meias()))
        self.assertEqual(d["quantidade_por_sessao"], "520")  # maior capacidade do evento
        self.assertEqual(d["limite_por_pedido"], "6")

    def test_gratuito_e_so_inteira(self):
        self.assertEqual(ing.formulario_do_modelo(self.e, "gratuito")["preco_inteira"], "0,00")
        self.assertFalse(ing.formulario_do_modelo(self.e, "so_inteira")["tem_meia"])


class Validacao(ComSessoes):
    def test_ingresso_valido_grava_inteira_e_meias(self):
        r = ing.validar(self.e, self.form())
        self.assertTrue(r.ok, r.erros)
        t = ing.salvar(self.e, r)
        esperado = (Decimal("80.00"), True, None, 520)
        self.assertEqual((t.preco_inteira, t.tem_meia, t.max_meias_por_sessao, t.quantidade_por_sessao), esperado)
        self.assertEqual(set(t.tipos_entrada.values_list("nome", flat=True)) - {"Inteira"},
                         set(ing.tipos_de_meia().values_list("nome", flat=True)))
        self.assertIn("Inteira", t.tipos_entrada.values_list("nome", flat=True))

    def test_obrigatorios_e_faixas(self):
        r = ing.validar(self.e, self.form(nome=" ", preco_inteira="-1", quantidade_por_sessao="0", limite_por_pedido="0",
                                          tipos_meia=[], meia_percentual="150"))
        self.assertEqual(set(r.erros), {"nome", "preco_inteira", "quantidade_por_sessao", "limite_por_pedido",
                                        "tipos_meia", "meia_percentual"})

    def test_quantidade_acima_da_capacidade(self):
        r = ing.validar(self.e, self.form(quantidade_por_sessao="600"))
        self.assertEqual(r.erros, {"quantidade_por_sessao": "Quantidade 600 acima da capacidade da sessão (máx. 520)"})

    def test_gratuito_nao_tem_meia(self):
        r = ing.validar(self.e, self.form(preco_inteira="0"))
        self.assertEqual(r.erros, {"tem_meia": "Ingresso gratuito não tem meia-entrada"})
        self.assertTrue(ing.validar(self.e, self.form(preco_inteira="0", tem_meia=False)).ok)

    def test_meia_valor_fixo_ate_a_inteira(self):
        self.assertEqual(ing.validar(self.e, self.form(meia_regra="valor_fixo", meia_valor="90")).erros,
                         {"meia_valor": "Informe o preço da meia, de 0,00 até o preço da inteira"})
        r = ing.validar(self.e, self.form(meia_regra="valor_fixo", meia_valor="30,00"))
        self.assertEqual(ing.salvar(self.e, r).meia_valor, Decimal("30.00"))

    def test_maximo_de_meias_abaixo_de_40_por_cento_so_alerta(self):
        r = ing.validar(self.e, self.form(max_meias_por_sessao="100"))
        self.assertTrue(r.ok)
        self.assertEqual(len(r.avisos), 1)
        self.assertIn("abaixo de 40%", r.avisos[0])
        self.assertEqual(ing.validar(self.e, self.form(max_meias_por_sessao="208")).avisos, [])  # 40% de 520

    def test_datas_proprias(self):
        r = ing.validar(self.e, self.form(periodo="datas", venda_inicio="10/12/2026 10:00", venda_fim="2026-12-09T10:00"))
        self.assertEqual(r.erros, {"venda_fim": "O fim das vendas precisa ser depois do início"})
        r = ing.validar(self.e, self.form(periodo="datas", venda_inicio="10/12/2026 10:00", venda_fim="2026-12-19T12:00"))
        t = ing.salvar(self.e, r)
        self.assertEqual(ing.formulario_do_ingresso(t)["venda_inicio"], "10/12/2026 10:00")

    def test_editar_tira_meia(self):
        t = ing.salvar(self.e, ing.validar(self.e, self.form()))
        ing.salvar(self.e, ing.validar(self.e, self.form(tem_meia=False)), t)
        self.assertEqual(list(t.tipos_entrada.values_list("nome", flat=True)), ["Inteira"])


class ListaDeIngressos(ComSessoes):
    def criar(self, **kw):
        return ing.salvar(self.e, ing.validar(self.e, self.form(**kw)))

    def test_duplicar_mover_e_excluir(self):
        a = self.criar(nome="Ingresso do espetáculo")
        b = ing.duplicar(a)
        self.assertEqual(b.nome, "Ingresso do espetáculo (cópia)")
        self.assertEqual(b.tipos_entrada.count(), a.tipos_entrada.count())
        ing.mover(b, -1)
        self.assertEqual(list(TipoIngresso.objects.filter(evento=self.e).values_list("pk", flat=True)), [b.pk, a.pk])
        self.assertIsNone(ing.excluir(b))
        self.assertFalse(TipoIngresso.objects.filter(pk=b.pk).exists())

    def test_ingresso_com_vendas_nao_e_excluido(self):
        a = self.criar()
        sessao = self.e.locais.get(local=self.unifemm).sessoes.get()
        EstoqueSessao.objects.create(tipo_ingresso=a, sessao=sessao, ocupados=1)
        self.assertIn("já tem vendas", ing.excluir(a))
        self.assertTrue(TipoIngresso.objects.filter(pk=a.pk).exists())

    def test_resumo_por_sessao(self):
        self.criar(quantidade_por_sessao="300", max_meias_por_sessao="150")
        r = ing.resumo_por_sessao(self.e)
        self.assertEqual([(x["capacidade"], x["a_venda"], x["meias"]) for x in r], [(520, 300, "150"), (100, 100, "100")])

    def test_resumo_sem_limite_de_meias(self):
        self.criar()
        self.assertEqual([x["meias"] for x in ing.resumo_por_sessao(self.e)], ["Sem limite", "Sem limite"])


class EtapaIngressoNaTela(ComSessoes):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.adm)
        self.url = reverse("eventos:ingresso", args=[self.e.pk])

    def post(self, **dados):
        return self.client.post(self.url, dados)

    def test_modelo_preenche_e_salvar_grava(self):
        r = self.post(acao="modelo-inteira_meia")
        self.assertContains(r, "Preenchido pelo modelo Inteira + Meia")
        self.assertContains(r, 'value="520"')
        self.assertContains(r, "Meia-entrada estudante")
        dados = {**self.form(), "acao": "salvar-ingresso", "tem_meia": "1", "visivel": "1", "periodo": "janela"}
        r = self.client.post(self.url, dados)
        self.assertRedirects(r, self.url)
        tela = self.client.get(self.url)
        self.assertContains(tela, "Ingressos do evento (1)")
        self.assertContains(tela, "Inteira R$ 80,00 · Meia R$ 40,00 (4 tipos)")
        self.assertContains(tela, "Sem limite")
        # Com ingresso salvo, ele vem primeiro: modelos recolhidos, Editar à vista, Duplicar e Excluir em Mais ações.
        corpo = tela.content.decode()
        self.assertIn("Adicionar outro ingresso a partir de um modelo", corpo)
        self.assertNotIn('<p class="rotulo">Modelos</p>', corpo)
        self.assertLess(corpo.index(">Editar<"), corpo.index("Mais ações"))
        self.assertLess(corpo.index("Mais ações"), corpo.index(">Duplicar<"))
        self.assertContains(tela, "Limite de meia-entrada")
        self.assertContains(tela, "Capacidade da sessão")

    def test_erros_voltam_no_formulario(self):
        dados = {**self.form(preco_inteira="", quantidade_por_sessao="700"), "acao": "salvar-ingresso", "tem_meia": "1"}
        r = self.client.post(self.url, dados)
        self.assertContains(r, "Informe o preço da inteira")
        self.assertContains(r, "Quantidade 700 acima da capacidade da sessão (máx. 520)")
        self.assertFalse(TipoIngresso.objects.exists())

    def test_editar_duplicar_excluir_pela_tela(self):
        t = ing.salvar(self.e, ing.validar(self.e, self.form()))
        self.assertContains(self.post(acao=f"editar-{t.pk}"), "Editar ingresso")
        self.post(acao=f"duplicar-{t.pk}")
        self.assertEqual(TipoIngresso.objects.count(), 2)
        self.post(acao=f"excluir-{t.pk}")
        self.assertEqual(TipoIngresso.objects.count(), 1)

    def test_ingresso_de_outro_evento_da_404(self):
        outro = self.evento("Recital")
        t = ing.salvar(outro, ing.validar(outro, self.form()))
        self.assertEqual(self.post(acao=f"excluir-{t.pk}").status_code, 404)

    def test_comeca_com_configurar_agora_ou_depois(self):
        tela = self.client.get(self.url)
        self.assertContains(tela, "Configurar ingressos")
        self.assertContains(tela, "Configurar depois")
        self.assertNotContains(tela, "Salvar ingresso e continuar")
        self.assertNotContains(tela, 'value="modelo-gratuito"')

    def test_configurar_depois_vai_para_a_revisao(self):
        r = self.post(acao="depois")
        self.assertRedirects(r, reverse("eventos:revisar", args=[self.e.pk]), fetch_redirect_response=False)
        self.e.refresh_from_db()
        self.assertEqual(self.e.etapa_assistente, 4)
        self.assertContains(self.client.get(r.url), "Ingressos ficam para depois.")

    def test_modelos_dizem_o_que_carregam(self):
        r = self.post(acao="configurar")
        self.assertContains(r, "R$ 0,00 · sem meia-entrada")
        self.assertContains(r, "Meia ligada: 50% da inteira, todos os tipos de meia, sem limite de meias")
        self.assertContains(r, "Um preço só · sem meia-entrada")
        self.assertContains(r, "Sem meia-entrada; ligue se precisar")

    def test_continuar_com_o_formulario_aberto_salva_o_ingresso(self):
        r = self.post(acao="modelo-inteira_meia")
        self.assertContains(r, "Salvar ingresso e continuar")
        self.assertNotContains(r, "Salvar e continuar →")
        dados = {**self.form(), "acao": "proximo", "form_aberto": "1", "tem_meia": "1", "visivel": "1", "periodo": "janela"}
        r = self.client.post(self.url, dados)
        self.assertRedirects(r, reverse("eventos:revisar", args=[self.e.pk]))
        self.assertEqual(TipoIngresso.objects.filter(evento=self.e).count(), 1)

    def test_continuar_com_erro_fica_na_etapa_e_abre_mais_opcoes(self):
        dados = {**self.form(preco_inteira=""), "acao": "proximo", "form_aberto": "1", "tem_meia": "1"}
        r = self.client.post(self.url, dados)
        self.assertContains(r, "Informe o preço da inteira")
        self.assertNotContains(r, 'class="mais-opcoes" open')
        self.assertFalse(TipoIngresso.objects.exists())
        dados = {**self.form(tipos_meia=[]), "acao": "proximo", "form_aberto": "1", "tem_meia": "1"}
        r = self.client.post(self.url, dados)
        self.assertContains(r, "Escolha ao menos um tipo de meia aceito")
        self.assertContains(r, 'class="mais-opcoes" open')

    def test_proximo_avanca_para_revisar(self):
        r = self.post(acao="proximo")
        self.assertRedirects(r, reverse("eventos:revisar", args=[self.e.pk]))
        self.e.refresh_from_db()
        self.assertEqual(self.e.etapa_assistente, 4)
        self.assertContains(self.client.get(reverse("eventos:lista")), "Parou em: Revisar e publicar")
