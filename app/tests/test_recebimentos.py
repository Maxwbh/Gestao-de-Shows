"""Financeiro › Recebimentos: resultado do evento (HU-080), recebimentos por pedido (HU-081)
e caixa antecipado dos kits (HU-182)."""
from datetime import timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

from comum import datas
from contas.models import MembroEquipe, Perfil, Usuario
from financeiro import painel as pn
from financeiro import reembolsos as rb
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from privacidade.models import RegistroAuditoria
from tests.test_compra import SENHA
from tests.test_emissao import Pago
from tests.test_kits_compra import ComKitAVenda

URL = reverse("financeiro:recebimentos")


class ComVendas(Pago):
    def setUp(self):
        super().setUp()
        self.pedido = self.pagar(2, 0)
        self.client.force_login(self.adm)

    def ver(self, **params):
        return self.client.get(URL, {"evento": self.e.pk, **params})

    def membro(self, perfil, email):
        u = Usuario.objects.create_user(email, SENHA, nome=f"Equipe {perfil}")
        MembroEquipe.objects.create(usuario=u, perfis=[perfil])
        return u


class Resultado(ComVendas):
    def test_cartoes_meio_tipo_e_pedido_com_cpf_completo(self):
        r = self.ver()
        self.assertContains(r, "Receita bruta")
        self.assertContains(r, "R$ 160,00")
        self.assertContains(r, "Pix</dt>")
        self.assertContains(r, "Inteira</dt>")
        self.assertContains(r, f"#{self.pedido.numero}")
        self.assertContains(r, "529.982.247-25")
        self.assertContains(r, "selo-recebimento-pago")

    def test_reembolso_concluido_sai_do_valor_pago(self):
        with self.captureOnCommitCallbacks(execute=True):
            rb.manual(self.pedido, [self.pedido.itens.first().pk], self.adm, "Teste", timezone.now())
        res = pn.resultado(self.e, pn.Periodo(fuso=self.e.fuso_horario))
        self.assertEqual((res.pagos, res.reembolsos, res.valor_pago, res.reembolsos_n), (160, 80, 80, 1))
        self.assertContains(self.ver(), "Parcialmente reembolsado")

    def test_cartao_com_acrescimo_conta_no_valor_pago(self):
        Cobranca.objects.filter(pedido=self.pedido).update(meio="cartao", parcelas=6, acrescimo=Decimal("12.50"))
        res = pn.resultado(self.e, pn.Periodo(fuso=self.e.fuso_horario))
        self.assertEqual((res.bruta, res.pagos, res.acrescimo), (160, Decimal("172.50"), Decimal("12.50")))
        self.assertEqual([m["rotulo"] for m in res.por_meio], ["Cartão (link C6)"])
        self.assertContains(self.ver(), "Cartão 6x")

    def test_aguardando_pagamento_aparece_na_lista(self):
        outro = self.comprador("outra@exemplo.test", cpf="11144477735")
        self.client.force_login(outro)
        self.adicionar(1, 0)
        self.carrinho(acao="continuar")
        pedido = outro.pedidos.get()
        self.participantes(pedido)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        self.client.force_login(self.adm)
        r = self.ver()
        self.assertContains(r, "Aguardando pagamento")
        self.assertContains(r, "111.444.777-35")
        self.assertEqual(pn.resultado(self.e, pn.Periodo(fuso=self.e.fuso_horario)).pedidos, 1)
        # Plano de UX, E1: a situação filtra a lista e o CSV no mesmo recorte.
        so_pagos = self.ver(situacao="Pago")
        self.assertNotContains(so_pagos, "111.444.777-35")
        self.assertContains(so_pagos, "Exportar CSV (1 pedido)")
        self.assertContains(so_pagos, "Situação: Pago.")
        csv = self.ver(situacao="Aguardando pagamento", exportar="pedidos").content.decode()
        self.assertIn("111.444.777-35", csv)
        self.assertNotIn(";Pago", csv)
        self.assertContains(self.ver(situacao="inventada"), "Exportar CSV (2 pedidos)")

    def test_periodo(self):
        amanha = timezone.localdate() + timedelta(days=2)
        r = self.ver(de=datas.exibir_data(amanha))
        self.assertContains(r, "Nenhum pedido no período.")
        self.assertContains(r, f"a partir de {datas.exibir_data(amanha)}")
        r = self.ver(de="31/02/2026")
        self.assertContains(r, "Use dd/mm/aaaa.")

    def test_csv_com_cpf_completo_e_auditoria(self):
        r = self.ver(exportar="pedidos")
        self.assertEqual(r["Content-Type"], "text/csv; charset=utf-8")
        texto = r.content.decode()
        self.assertIn("Pedido;Comprador;CPF;Meio;Data do pagamento;Recebido;Devolvido;Saldo (valor pago);Data da devolução;Situação", texto)
        self.assertIn(f"{self.pedido.numero};Maria Souza;529.982.247-25;Pix;", texto)
        self.assertIn(";160,00;0,00;160,00;;Pago", texto)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="financeiro.exportar_recebimentos").exists())

    def test_perfis(self):
        self.client.force_login(self.membro(Perfil.PRODUTOR, "prod@expressar.test"))
        self.assertEqual(self.ver().status_code, 200)
        self.client.force_login(self.membro(Perfil.PORTARIA, "porta@expressar.test"))
        self.assertEqual(self.ver().status_code, 403)

    def test_menu(self):
        self.assertContains(self.client.get(reverse("financeiro:reembolsos")), URL)


class AberturaDaTela(ComVendas):
    """2ª revisão de UX: abria no evento mais novo, sem vendas, com R$ 0,00 e sem dizer de qual evento eram os totais."""

    def setUp(self):
        super().setUp()
        from eventos.models import Evento
        novo = Evento.objects.get(pk=self.e.pk)
        novo.pk, novo.slug, novo.nome = None, "evento-sem-vendas", "Evento sem vendas"
        novo.publicado_em = timezone.now() + timedelta(days=1)
        novo.save()
        self.novo = novo

    def test_abre_no_evento_com_vendas_mostra_o_nome_e_lembra_a_escolha(self):
        r = self.client.get(URL)
        self.assertEqual(r.context["evento"], self.e)
        self.assertContains(r, f'<h2 id="resumo-financeiro-titulo"><span>{self.e.nome}</span>', html=False)
        self.assertContains(r, "Todos os eventos:")
        self.assertContains(self.client.get(URL, {"evento": self.novo.pk}), "<span>Evento sem vendas</span>", html=False)
        # Volta ao último evento escolhido.
        self.assertEqual(self.client.get(URL).context["evento"], self.novo)

    def test_consolidado_soma_os_eventos(self):
        linhas, total = pn.consolidado([self.e, self.novo])
        self.assertEqual(total, sum(li["valor_pago"] for li in linhas))
        self.assertGreater(total, 0)
        self.assertEqual([li["valor_pago"] for li in linhas if li["evento"] == self.novo], [0])


class CaixaDosKits(ComKitAVenda):
    def pagar_kit(self, chave):
        pedido = self.reservar(1)
        self.client.post(reverse("pedidos:kit_pedido", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso(chave, cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        return pedido

    def test_kits_por_data_publico_e_csv(self):
        self.pagar_kit("k1")
        self.pagar_kit("k2")
        dias = pn.kits_por_data(self.e, pn.Periodo(fuso=self.e.fuso_horario))
        self.assertEqual([(d["kits"], d["valor"], d["acumulado"]) for d in dias], [(2, 500, 500)])
        self.client.force_login(self.adm)
        r = self.client.get(URL, {"evento": self.e.pk, "aba": "kits"})
        self.assertContains(r, "Valores pagos dos kits por data")
        self.assertContains(r, "R$ 500,00")
        self.assertContains(r, "Usos de cupons disponíveis")
        self.assertContains(r, "Público esperado")
        csv = self.client.get(URL, {"evento": self.e.pk, "aba": "kits", "exportar": "kits"}).content.decode()
        self.assertIn("Data;Kits vendidos;Valor pago;Reembolsos;Valor pago no dia;Acumulado", csv)
        self.assertIn(";2;500,00;0,00;500,00;500,00", csv)
        res = pn.resultado(self.e, pn.Periodo(fuso=self.e.fuso_horario))
        self.assertEqual((res.kits, res.pagos_kits, res.pagos_ingressos), (2, 500, 0))
