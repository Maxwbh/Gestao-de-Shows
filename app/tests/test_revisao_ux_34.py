"""3.4ª revisão de UX — Financeiro: evento fixo na exportação (F01), período inválido sem CSV (F02), rateio dos
centavos do acréscimo (F03), colunas recebido/devolvido/saldo, contestações à parte e resumo no topo."""
from datetime import date, timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

from financeiro import chargebacks as cb
from financeiro import painel as pn
from financeiro import reembolsos as rb
from financeiro.models import Reembolso
from pagamentos.models import Cobranca
from tests.test_conciliacao import Base as BaseConciliacao
from tests.test_recebimentos import URL, AberturaDaTela, ComVendas
from tests.test_reembolsos import ComPedidoPago


class EventoFixoNaExportacao(AberturaDaTela):
    """F01: escolher outro evento em outra aba não muda o evento de um link de exportação já na tela."""

    def test_links_levam_o_evento_efetivo_mesmo_vindo_da_sessao(self):
        r = self.client.get(URL)  # sem ?evento: abre no evento com vendas
        self.assertEqual(r.context["evento"], self.e)
        self.assertIn(f"evento={self.e.pk}", r.context["consulta"])
        self.assertContains(r, f"evento={self.e.pk}&amp;aba=resultado&exportar=pedidos", html=False)
        # Outra aba escolhe o outro evento (a sessão muda); o link da primeira continua no Festival.
        self.client.get(URL, {"evento": self.novo.pk})
        csv = self.client.get(URL, {"evento": self.e.pk, "aba": "resultado", "exportar": "pedidos"})
        self.assertIn(f"recebimentos-{self.e.slug}-", csv["Content-Disposition"])
        self.assertIn(str(self.pedido.numero), csv.content.decode())

    def test_id_explicito_invalido_e_recusado(self):
        self.assertEqual(self.client.get(URL, {"evento": "999999"}).status_code, 404)
        self.assertEqual(self.client.get(URL, {"evento": "999999", "exportar": "pedidos"}).status_code, 404)


class PeriodoInvalido(ComVendas):
    """F02: data inválida ou intervalo invertido não somam nem exportam."""

    def test_data_impossivel_nao_exporta(self):
        r = self.ver(de="31/02/2026", exportar="pedidos")
        self.assertEqual(r.status_code, 400)
        self.assertNotIn("Content-Disposition", r)
        self.assertIn("Data inválida. Use dd/mm/aaaa.", r.content.decode())

    def test_intervalo_invertido_nao_soma_nem_exporta(self):
        r = self.ver(de="30/12/2026", ate="28/12/2026")
        self.assertContains(r, "A data final deve ser igual ou posterior à inicial.")
        self.assertContains(r, 'value="30/12/2026"')  # a entrada fica como foi digitada
        self.assertContains(r, 'aria-describedby="ate-erro" autofocus')
        self.assertContains(r, "Corrija o período para ver os totais e exportar.")
        self.assertNotContains(r, "resumo-financeiro-titulo")
        self.assertNotContains(r, "Exportar CSV")
        self.assertEqual(self.ver(de="30/12/2026", ate="28/12/2026", exportar="kits", aba="kits").status_code, 400)

    def test_periodo_valido_sem_vendas_exporta_zero_e_diz_o_periodo_no_nome(self):
        antes = timezone.localdate() - timedelta(days=30)
        de, ate = antes - timedelta(days=2), antes
        r = self.ver(de=de.strftime("%d/%m/%Y"), ate=ate.strftime("%d/%m/%Y"), exportar="pedidos")
        self.assertEqual(r.status_code, 200)
        self.assertIn(f"recebimentos-{self.e.slug}-{de.isoformat()}-a-{ate.isoformat()}.csv", r["Content-Disposition"])
        self.assertEqual(len(r.content.decode().strip().splitlines()), 1)  # só o cabeçalho


class RateioDosCentavos(ComVendas):
    """F03: a soma das partes é sempre o acréscimo cobrado."""

    def test_maior_resto_com_desempate_estavel(self):
        partes = pn.rateio(Decimal("10.00"), [(3, Decimal("64")), (1, Decimal("64")), (2, Decimal("64"))])
        self.assertEqual(partes, {1: Decimal("3.34"), 2: Decimal("3.33"), 3: Decimal("3.33")})
        partes = pn.rateio(Decimal("10.00"), [(1, Decimal("50")), (2, Decimal("64")), (3, Decimal("80"))])
        self.assertEqual(sum(partes.values()), Decimal("10.00"))
        self.assertEqual(pn.rateio(Decimal("0"), [(1, Decimal("5"))]), {1: Decimal("0")})

    def test_pedido_soma_o_valor_cobrado(self):
        # 2 × R$ 80,00 com R$ 0,03 de acréscimo: o arredondamento item a item dava 0,02 + 0,02 = 0,04.
        Cobranca.objects.filter(pedido=self.pedido).update(meio="cartao", parcelas=3, acrescimo=Decimal("0.03"))
        res = pn.resultado(self.e, pn.Periodo(fuso=self.e.fuso_horario))
        self.assertEqual((res.acrescimo, res.pagos), (Decimal("0.03"), Decimal("160.03")))
        linha = pn.pedidos(self.e, pn.Periodo(fuso=self.e.fuso_horario))[0]
        self.assertEqual(linha["valor"], Decimal("160.03"))

    def test_devolucao_parcial_nao_redistribui_o_centavo(self):
        Cobranca.objects.filter(pedido=self.pedido).update(meio="cartao", parcelas=3, acrescimo=Decimal("0.03"))
        antes = {i.pk: pn.acrescimo(i) for i in self.pedido.itens.select_related("pedido")}
        with self.captureOnCommitCallbacks(execute=True):
            rb.manual(self.pedido, [self.pedido.itens.first().pk], self.adm, "Teste", timezone.now())
        depois = {i.pk: pn.acrescimo(i) for i in self.pedido.itens.select_related("pedido")}
        self.assertEqual(antes, depois)


class ColunasEContestacoes(ComVendas):
    def test_lista_e_csv_com_recebido_devolvido_e_saldo(self):
        with self.captureOnCommitCallbacks(execute=True):
            rb.manual(self.pedido, [self.pedido.itens.first().pk], self.adm, "Teste", timezone.now())
        r = self.ver(situacao="Parcialmente reembolsado")
        self.assertContains(r, "1 pedido filtrado</strong> (Parcialmente reembolsado): recebido R$ 160,00 · "
                               "devolvido R$ 80,00 · saldo R$ 80,00.", html=False)
        self.assertContains(r, "Os totais do topo são do período inteiro.")
        csv = self.ver(exportar="pedidos").content.decode()
        self.assertIn(";160,00;80,00;80,00;", csv)
        # O "Valor pago" do topo é a soma dos saldos.
        self.assertContains(r, '<div class="resumo-financeiro-total"><dt>Valor pago</dt><dd>R$ 80,00</dd></div>', html=False)

    def test_contestacao_aparece_a_parte_sem_descontar_de_novo(self):
        Cobranca.objects.filter(pedido=self.pedido).update(meio="cartao", parcelas=1)
        dados = {"valor_decimal": Decimal("80.00"), "dia": date.today(), "motivo": "Código 4837 do banco"}
        with self.captureOnCommitCallbacks(execute=True):
            c = cb.registrar(self.pedido, dados, self.adm, timezone.now())
        res = pn.resultado(self.e, pn.Periodo(fuso=self.e.fuso_horario))
        self.assertEqual((res.pagos, res.reembolsos, res.contestacoes, res.contestacoes_n), (0, 0, Decimal("80.00"), 1))
        r = self.ver()
        self.assertContains(r, "1 pedido contestado no cartão (R$ 80,00)")
        self.assertContains(r, f"/painel/financeiro/chargebacks/{c.pk}/")
        self.assertContains(r, "não é reembolso")


class ResumoNoTopo(ComVendas):
    def test_resumo_vem_antes_dos_filtros_e_exportar_fica_junto_do_filtrar(self):
        html = self.ver().content.decode()
        self.assertLess(html.index("resumo-financeiro-titulo"), html.index('class="filtros-participantes"'))
        botoes = html[html.index('class="campo-botoes"'):]
        botoes = botoes[:botoes.index("</div>")]
        self.assertIn(">Filtrar</button>", botoes)
        self.assertIn("Exportar CSV (1 pedido)", botoes)
        self.assertNotIn("todos-eventos", html)  # um evento só: sem a visão de todos


class TodosOsEventosNoFim(AberturaDaTela):
    def test_visao_de_todos_os_eventos_fica_depois_dos_detalhes(self):
        html = self.client.get(URL, {"evento": self.e.pk}).content.decode()
        self.assertLess(html.index("Recebimentos por pedido"), html.index('class="cartao-secao todos-eventos"'))


class ConciliacaoDizOQueFalta(BaseConciliacao):
    """Nível 4: o resultado diz o que confere, o que difere, o que ficou sem resposta e o que segue aberto."""

    def copia(self, c, sufixo):
        nova = Cobranca.objects.get(pk=c.pk)
        nova.pk, nova.id_externo = None, f"{c.id_externo[:20]}{sufixo}"
        nova.save()
        return nova

    def test_resumo_da_conferencia(self):
        ok = self.cobranca()
        diferente, sem = self.copia(ok, "dif"), self.copia(ok, "sem")
        self.api.pix[ok.id_externo] = {"pago": True, "status": "liquidado", "valor": ok.valor_cobrado}
        self.api.pix[diferente.id_externo] = {"pago": True, "status": "liquidado", "valor": diferente.valor_cobrado + 10}
        self.api.falha.add(sem.id_externo)
        conc = self.conciliar()
        self.assertEqual(conc.resumo, "1 confere · 1 diferença · 1 sem resposta")
        self.assertEqual((conc.abertas, conc.novas), (2, 2))
        # Repetir não duplica: 0 novas, 2 abertas — e a tela diz as duas coisas, com Consultar de novo.
        conc = self.conciliar()
        self.assertEqual((conc.abertas, conc.novas), (2, 0))
        self.client.force_login(self.adm)
        tela = self.client.get(reverse("financeiro:conciliacao")).content.decode()
        self.assertIn("1 confere · 1 diferença · 1 sem resposta", tela)
        self.assertIn("<strong>2 abertas</strong> · 0 novas", tela)
        self.assertIn("Consultar de novo", tela)
        # O banco volta a responder: a falha de comunicação fecha sozinha.
        self.api.falha.clear()
        self.api.pix[sem.id_externo] = {"pago": True, "status": "liquidado", "valor": sem.valor_cobrado}
        conc = self.conciliar()
        self.assertEqual((conc.resumo, conc.abertas), ("2 conferem · 1 diferença · 0 sem resposta", 1))

    def test_mensagem_do_conferir_agora(self):
        c = self.cobranca()
        self.api.falha.add(c.id_externo)
        self.client.force_login(self.adm)
        from unittest import mock
        with mock.patch("financeiro.views_conciliacao.obter_api", return_value=self.api):
            r = self.client.post(reverse("financeiro:conciliacao"), {"acao": "conciliar", "de": self.hoje.strftime("%d/%m/%Y"),
                                                                     "ate": self.hoje.strftime("%d/%m/%Y")}, follow=True)
        self.assertContains(r, "0 conferem · 0 diferenças · 1 sem resposta")
        self.assertContains(r, "1 aberta · 1 nova.")
        self.assertContains(r, "use Consultar de novo")


class PreviaDoReembolso(ComPedidoPago):
    """Nível 3: quanto volta, antes de registrar."""

    def test_revisar_mostra_valor_restante_e_efeito_sem_gravar(self):
        self.client.force_login(self.adm)
        url = reverse("financeiro:reembolso_novo")
        tela = self.client.get(url + f"?pedido={self.pedido.numero}")
        self.assertContains(tela, 'data-valor="80.00"')
        self.assertContains(tela, 'class="previa-reembolso" role="status" data-total-ativo="160.00"')
        r = self.client.post(url, {"pedido": self.pedido.numero, "item": [self.itens[1].pk], "motivo": "Pedido duplicado",
                                   "acao": "revisar"})
        self.assertContains(r, "1 ingresso · Devolver R$ 80,00</strong> · Restam R$ 80,00 no pedido", html=False)
        self.assertContains(r, "o ingresso é cancelado e o lugar volta à venda")
        self.assertContains(r, 'value="confirmar" data-enviando="Registrando…"')
        self.assertFalse(Reembolso.objects.exists())
        sem_motivo = self.client.post(url, {"pedido": self.pedido.numero, "item": [self.itens[1].pk], "acao": "revisar"})
        self.assertContains(sem_motivo, "Informe o motivo do reembolso")
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(url, {"pedido": self.pedido.numero, "item": [self.itens[1].pk], "motivo": "Pedido duplicado",
                                   "acao": "confirmar"})
        self.assertEqual(Reembolso.objects.get().valor, Decimal("80.00"))

    def test_revisao_diz_como_o_valor_volta(self):
        self.client.force_login(self.adm)
        url = reverse("financeiro:reembolso_novo")
        dados = {"pedido": self.pedido.numero, "item": [self.itens[1].pk], "motivo": "Pedido duplicado", "acao": "revisar"}
        Cobranca.objects.filter(pedido=self.pedido).update(meio="pix")
        r = self.client.post(url, dados)
        self.assertContains(r, "O valor volta pelo mesmo meio de pagamento. No Pix, a devolução sai pelo banco automaticamente.")
        Cobranca.objects.filter(pedido=self.pedido).update(meio="cartao", parcelas=3, acrescimo=Decimal("9.60"))
        r = self.client.post(url, dados)
        self.assertContains(r, "No cartão, o ADM faz o estorno no banco")
        self.assertContains(r, "As parcelas são tratadas pela administradora do cartão do comprador; "
                               "o valor acima não inclui o acréscimo do parcelamento.")
        Cobranca.objects.filter(pedido=self.pedido).update(acrescimo=Decimal("0"))
        self.assertNotContains(self.client.post(url, dados), "não inclui o acréscimo")
