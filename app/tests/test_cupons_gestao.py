"""Cupons no painel (HU-130 a 132, 134, 135) e as regras novas na compra: R$ por pedido e
mínimo/máximo de ingressos no pedido."""
from datetime import timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

from comum.models import TipoDesconto
from contas.models import Perfil
from cupons import gestao
from cupons.models import Cupom, FaixaCupom, UsoCupom
from pagamentos import servicos as pagamentos
from pedidos import carrinho as cart
from privacidade.models import RegistroAuditoria
from tests.test_compra import Comprador
from tests.test_eventos import membro


class ComCupons(Comprador):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.adm)

    def novo(self, **extra):
        dados = {"eventos": [self.e.pk], "codigo": "MOSTRA10", "tipo_desconto": "percentual", "valor": "10",
                 "vale_para": "inteira_e_meia", "acao": "salvar"}
        return self.client.post(reverse("cupons:novo"), dados | extra)

    def cupom(self, codigo="EXPRESSAR10", **campos):
        c = Cupom.objects.create(codigo=codigo, origem=Cupom.Origem.PROMOCIONAL,
                                 **({"tipo_desconto": "percentual", "valor_desconto": Decimal("10")} | campos))
        c.eventos.add(self.e)
        return c


class Lista(ComCupons):
    def test_so_a_equipe_com_perfil_ve(self):
        self.client.force_login(membro("eva@expressar.test", Perfil.PORTARIA))
        self.assertEqual(self.client.get(reverse("cupons:lista")).status_code, 403)

    def test_busca_filtros_e_situacoes(self):
        self.cupom("EXPRESSAR10", limite_usos=100, usos_feitos=8)
        self.cupom("ESGOTOU5", limite_usos=5, usos_feitos=5)
        self.cupom("PAUSADO20", situacao=Cupom.Situacao.PAUSADO)
        self.cupom("VENCEU", valido_ate=timezone.now() - timedelta(days=1))
        self.cupom("FAMILIA20", tipo_desconto="valor_pedido", valor_desconto=Decimal("20"))
        url = reverse("cupons:lista")
        tela = self.client.get(url)
        for texto in ("EXPRESSAR10", "8 / 100", "Esgotado", "Pausado", "Expirado", "R$ 20,00 por pedido", "Criar cupom"):
            self.assertContains(tela, texto)
        tela = self.client.get(url, {"q": "expressar"})
        self.assertContains(tela, "EXPRESSAR10")
        self.assertNotContains(tela, "FAMILIA20")
        tela = self.client.get(url, {"status": "esgotado"})
        self.assertContains(tela, "ESGOTOU5")
        self.assertNotContains(tela, 'codigo">EXPRESSAR10')
        self.assertContains(self.client.get(url, {"origem": "cortesia"}), "Nenhum cupom com esses filtros")

    def test_faixas_na_coluna_desconto(self):
        c = self.cupom("DESCONTO100", valor_desconto=Decimal("20"), usos_feitos=1)
        FaixaCupom.objects.create(cupom=c, ordem=1, quantidade=2, tipo_desconto="gratuito")
        tela = self.client.get(reverse("cupons:lista"))
        self.assertContains(tela, "100% nos 2 primeiros usos · depois 20%")
        self.assertContains(tela, "Faixa de 100%: 1 de 2 usos feitos")


class CriarEEditar(ComCupons):
    def test_cria_com_regras_e_resumo(self):
        tela = self.client.post(reverse("cupons:novo"), {
            "eventos": [self.e.pk], "codigo": "mostra10", "tipo_desconto": "percentual", "valor": "10",
            "vale_para": "so_inteira", "limite_usos": "50", "usos_por_cpf": "1", "valido_ate": "20/12/2030 23:59",
            "acao": "atualizar"})
        self.assertContains(tela, f"10% de desconto na Inteira em todos os ingressos do {self.e.nome}, até 20/12/2030 23:59, "
                                  "até 50 usos (1 por CPF).")
        r = self.novo(codigo="mostra10", vale_para="so_inteira", limite_usos="50", usos_por_cpf="1",
                      valido_ate="20/12/2030 23:59", min_ingressos_pedido="2", tipos_ingresso=[self.tipo.pk])
        c = Cupom.objects.get(codigo_normalizado="MOSTRA10")
        self.assertRedirects(r, reverse("cupons:editar", args=[c.pk]))
        self.assertEqual((c.origem, c.limite_usos, c.usos_por_cpf, c.min_ingressos_pedido), ("promocional", 50, 1, 2))
        self.assertEqual(list(c.tipos_ingresso.all()), [self.tipo])
        self.assertTrue(RegistroAuditoria.objects.filter(acao="cupom.criar", evento=self.e).exists())
        tela = self.client.get(r["Location"])
        self.assertContains(tela, "Copiar código")
        self.assertContains(tela, f"/e/{self.e.slug}/?cupom=MOSTRA10")

    def test_codigo_repetido_mantem_os_dados(self):
        self.cupom("MOSTRA10")
        tela = self.novo(valor="15")
        self.assertContains(tela, "O código MOSTRA10 já existe. Corrija ou gere outro.")
        self.assertContains(tela, 'value="15"')
        self.assertEqual(Cupom.objects.count(), 1)

    def test_tipos_de_desconto_e_validacoes(self):
        self.novo(codigo="GRATIS", tipo_desconto="gratuito", valor="")
        self.assertEqual(Cupom.objects.get(codigo="GRATIS").valor_desconto, None)
        self.novo(codigo="PEDIDO30", tipo_desconto="valor_pedido", valor="30,00")
        self.assertEqual(gestao.descricao(Cupom.objects.get(codigo="PEDIDO30")), "R$ 30,00 por pedido")
        tela = self.novo(codigo="ERRADO", valor="120", min_ingressos_pedido="3", max_ingressos_pedido="2", eventos=[])
        for erro in ("O percentual vai até 100%", "O máximo precisa ser maior ou igual ao mínimo", "Escolha ao menos um evento"):
            self.assertContains(tela, erro)

    def test_faixas_e_varios_eventos(self):
        outro = self.evento("Recital 2027")
        self.novo(codigo="DESCONTO100", valor="20", eventos=[self.e.pk, outro.pk], faixa_quantidade_0="2",
                  faixa_tipo_0="gratuito", faixa_valor_0="")
        c = Cupom.objects.get(codigo="DESCONTO100")
        self.assertEqual(c.eventos.count(), 2)
        self.assertEqual(list(c.faixas.values_list("quantidade", "tipo_desconto")), [(2, "gratuito")])
        tela = self.novo(codigo="FAIXAPEDIDO", tipo_desconto="valor_pedido", valor="20", faixa_quantidade_0="1",
                         faixa_tipo_0="percentual", faixa_valor_0="50")
        self.assertContains(tela, "Faixas valem por ingresso")

    def test_mudar_desconto_de_cupom_usado_pede_confirmacao_e_nao_mexe_nos_pedidos(self):
        pedido = self.ate_pagamento(1, 0)
        c = self.cupom("MOSTRA10")
        self.client.force_login(self.u)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "cupom", "codigo": "MOSTRA10"})
        uso = UsoCupom.objects.get(cupom=c)
        self.client.force_login(self.adm)
        url = reverse("cupons:editar", args=[c.pk])
        dados = {"eventos": [self.e.pk], "codigo": "MOSTRA10", "tipo_desconto": "percentual", "valor": "25",
                 "vale_para": "inteira_e_meia", "acao": "salvar"}
        tela = self.client.post(url, dados)
        self.assertContains(tela, "Este cupom já tem 1 uso. Confirme a mudança do desconto: os pedidos feitos não mudam.")
        c.refresh_from_db()
        self.assertEqual(c.valor_desconto, Decimal("10"))
        self.assertRedirects(self.client.post(url, dados | {"confirmar_desconto": "1"}), url)
        c.refresh_from_db()
        self.assertEqual(c.valor_desconto, Decimal("25"))
        self.assertEqual(UsoCupom.objects.get(pk=uso.pk).valor_desconto, uso.valor_desconto)


class PausarEDuplicar(ComCupons):
    def test_pausar_bloqueia_novos_usos_e_retomar_libera(self):
        c = self.cupom("MOSTRA10")
        acao = reverse("cupons:acao", args=[c.pk])
        self.client.post(acao, {"acao": "pausar"})
        c.refresh_from_db()
        self.assertEqual(c.situacao, "pausado")
        item = self.carrinho_com(1)
        self.assertEqual(cart.motivo_do_cupom(c, item, self.u, timezone.now()), "Cupom indisponível")
        self.client.force_login(self.adm)
        self.client.post(acao, {"acao": "retomar"})
        c.refresh_from_db()
        self.assertIsNone(cart.motivo_do_cupom(c, item, self.u, timezone.now()))

    def test_duplicar_copia_as_regras_pausada_com_codigo_novo(self):
        c = self.cupom("MOSTRA10", limite_usos=50, usos_feitos=7)
        FaixaCupom.objects.create(cupom=c, ordem=1, quantidade=2, tipo_desconto="gratuito")
        r = self.client.post(reverse("cupons:acao", args=[c.pk]), {"acao": "duplicar"})
        copia = Cupom.objects.exclude(pk=c.pk).get()
        self.assertRedirects(r, reverse("cupons:editar", args=[copia.pk]))
        self.assertNotEqual(copia.codigo, c.codigo)
        self.assertEqual((copia.situacao, copia.usos_feitos, copia.limite_usos, copia.faixas.count()), ("pausado", 0, 50, 1))

    def carrinho_com(self, n):
        self.u = self.comprador()
        self.client.force_login(self.u)
        self.adicionar(n, 0)
        from pedidos.models import Carrinho
        return Carrinho.objects.get(usuario=self.u).itens.select_related("sessao__evento_local__evento", "tipo_entrada").first()


class RegrasNaCompra(ComCupons):
    def test_valor_por_pedido_divide_entre_os_ingressos_e_conta_um_uso(self):
        c = self.cupom("FAMILIA100", tipo_desconto=TipoDesconto.VALOR_POR_PEDIDO, valor_desconto=Decimal("100"))
        pedido = self.ate_pagamento(2, 0, codigo="FAMILIA100")
        pedido.refresh_from_db()
        self.assertEqual((pedido.subtotal, pedido.desconto, pedido.total), (Decimal("160"), Decimal("100"), Decimal("60")))
        self.assertEqual(sorted(UsoCupom.objects.filter(cupom=c).values_list("valor_desconto", flat=True)),
                         [Decimal("20"), Decimal("80")])
        c.refresh_from_db()
        self.assertEqual(c.usos_feitos, 1)
        self.assertTrue(pagamentos.expirar_pedido(pedido.pk, timezone.now() + timedelta(hours=1)))
        c.refresh_from_db()
        self.assertEqual(c.usos_feitos, 0)

    def test_carrinho_mostra_o_valor_por_pedido_dividido(self):
        self.cupom("FAMILIA100", tipo_desconto=TipoDesconto.VALOR_POR_PEDIDO, valor_desconto=Decimal("100"))
        self.u = self.comprador()
        self.client.force_login(self.u)
        self.adicionar(2, 0)
        self.carrinho(acao="cupom", codigo="FAMILIA100")
        from pedidos.models import Carrinho
        r = cart.resumo(Carrinho.objects.get(usuario=self.u), self.u, timezone.now())
        self.assertEqual((r.subtotal, r.desconto), (Decimal("160"), Decimal("100")))

    def test_minimo_de_ingressos_no_pedido(self):
        self.cupom("GRUPO3", min_ingressos_pedido=3)
        self.u = self.comprador()
        self.client.force_login(self.u)
        self.adicionar(2, 0)
        tela = self.carrinho(acao="cupom", codigo="GRUPO3")
        self.assertEqual(tela.status_code, 302)
        tela = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(tela, "Cupom vale para pedidos a partir de 3 ingressos")
