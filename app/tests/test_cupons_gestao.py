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


class GerarEmMassa(ComCupons):
    """HU-133: prefixo, quantidade e regras; códigos de uso único; CSV com situação, pedido e data."""

    def gerar(self, **extra):
        dados = {"eventos": [self.e.pk], "prefixo": "sorteio", "quantidade": "25", "tipo_desconto": "percentual",
                 "valor": "50", "vale_para": "so_inteira", "acao": "gerar"}
        return self.client.post(reverse("cupons:novo_lote"), dados | extra)

    def test_gera_codigos_unicos_de_uso_unico_com_as_mesmas_regras(self):
        from cupons.models import LoteCupons
        r = self.gerar(min_ingressos_pedido="2")
        lote = LoteCupons.objects.get()
        self.assertRedirects(r, reverse("cupons:lote", args=[lote.pk]))
        codigos = list(lote.cupons.all())
        self.assertEqual(len(codigos), 25)
        self.assertEqual(len({c.codigo_normalizado for c in codigos}), 25)
        for c in codigos:
            self.assertRegex(c.codigo, r"^SORTEIO-[A-HJ-NP-Z2-9]{6}$")
            self.assertEqual((c.limite_usos, c.valor_desconto, c.vale_para, c.min_ingressos_pedido), (1, Decimal("50"), "so_inteira", 2))
            self.assertEqual(list(c.eventos.all()), [self.e])
        self.assertTrue(RegistroAuditoria.objects.filter(acao="cupom.lote_gerar", depois__quantidade=25).exists())
        # Os códigos não enchem a lista: o lote aparece numa linha, e a busca acha o código.
        tela = self.client.get(reverse("cupons:lista"))
        self.assertContains(tela, "SORTEIO-…")
        self.assertContains(tela, "0 usados de 25")
        self.assertNotContains(tela, f'codigo">{codigos[0].codigo}')
        self.assertContains(self.client.get(reverse("cupons:lista"), {"q": codigos[0].codigo}), "Lote SORTEIO")
        # Editar um código do lote leva ao lote.
        self.assertRedirects(self.client.get(reverse("cupons:editar", args=[codigos[0].pk])),
                             reverse("cupons:lote", args=[lote.pk]))

    def test_validacoes(self):
        self.gerar()
        tela = self.gerar(quantidade="10001")
        self.assertContains(tela, "Informe de 1 a 10.000 códigos")
        self.assertContains(tela, "Já existe um lote com o prefixo SORTEIO")
        self.assertContains(self.gerar(prefixo="com espaço", quantidade="0"), "Use até 20 letras ou números")

    def test_dez_mil_codigos(self):
        from cupons.models import LoteCupons
        self.gerar(quantidade="10.000", prefixo="GRANDE")
        self.assertEqual(LoteCupons.objects.get().cupons.count(), 10000)

    def test_uso_unico_na_compra_e_csv(self):
        from cupons.models import LoteCupons
        self.gerar(vale_para="inteira_e_meia")
        lote = LoteCupons.objects.get()
        codigo = lote.cupons.order_by("codigo").first().codigo
        pedido = self.ate_pagamento(2, 0, codigo=codigo)
        self.assertEqual(UsoCupom.objects.filter(cupom__lote=lote).count(), 1)  # 1 ingresso com desconto
        self.client.force_login(self.adm)
        csv = self.client.get(reverse("cupons:lote", args=[lote.pk]), {"exportar": "csv"})
        self.assertEqual(csv["Content-Type"], "text/csv; charset=utf-8")
        linhas = csv.content.decode("utf-8-sig").splitlines()
        self.assertEqual(linhas[0], "Código;Situação;Pedido;Data de uso")
        self.assertEqual(len(linhas), 26)
        self.assertTrue(linhas[1].startswith(f"{codigo};Reservado;#{pedido.numero};"))
        self.assertTrue(linhas[2].endswith(";Disponível;;"))
        self.assertTrue(RegistroAuditoria.objects.filter(acao="cupom.lote_exportar").exists())
        tela = self.client.get(reverse("cupons:lote", args=[lote.pk]))
        self.assertContains(tela, "<strong>1</strong> usado")
        self.assertContains(tela, "<strong>24</strong> disponíveis")
        # Outro comprador não usa o mesmo código.
        outro = self.comprador("joao@exemplo.test", cpf="11144477735")
        self.client.force_login(outro)
        self.adicionar(1, 0)
        self.carrinho(acao="cupom", codigo=codigo)
        self.continuar()
        self.assertFalse(UsoCupom.objects.filter(cupom__codigo=codigo, usuario=outro).exists())

    def test_pausar_e_retomar_o_lote(self):
        from cupons.models import LoteCupons
        self.gerar()
        lote = LoteCupons.objects.get()
        url = reverse("cupons:lote", args=[lote.pk])
        self.client.post(url, {"acao": "pausar"})
        self.assertEqual(lote.cupons.filter(situacao="pausado").count(), 25)
        self.assertContains(self.client.get(reverse("cupons:lista")), "selo-cupom-pausado")
        self.client.post(url, {"acao": "retomar"})
        self.assertEqual(lote.cupons.filter(situacao="ativo").count(), 25)
        self.assertEqual(RegistroAuditoria.objects.filter(acao__in=["cupom.lote_pausar", "cupom.lote_retomar"]).count(), 2)

    def test_outro_perfil_nao_ve_o_lote(self):
        from cupons.models import LoteCupons
        self.gerar()
        self.client.force_login(membro("fin@expressar.test", Perfil.FINANCEIRO))
        self.assertEqual(self.client.get(reverse("cupons:lote", args=[LoteCupons.objects.get().pk])).status_code, 403)


class FormulariosPadronizados(ComCupons):
    """Revisão dos cupons (30/12/2026): listas suspensas, valor com R$ ou %, switch Ativo, explicações em ⓘ."""

    def test_cupom_avulso_usa_listas_suspensas_e_switch(self):
        tela = self.client.get(reverse("cupons:novo"))
        self.assertContains(tela, '<select id="tipo_desconto" name="tipo_desconto">')
        self.assertContains(tela, '<select id="vale_para" name="vale_para"')
        self.assertContains(tela, 'data-mascara-valor')
        self.assertContains(tela, 'role="switch" name="ativo"')
        self.assertContains(tela, "Eventos permitidos")
        self.assertContains(tela, "Tipos de ingresso permitidos")
        self.assertNotContains(tela, 'type="radio" name="tipo_desconto"')

    def test_switch_desligado_salva_pausado_e_religado_retoma(self):
        self.novo(ativo_no_form="1")  # switch desligado: sem "ativo"
        c = Cupom.objects.get(codigo="MOSTRA10")
        self.assertEqual(c.situacao, Cupom.Situacao.PAUSADO)
        dados = {"eventos": [self.e.pk], "codigo": "MOSTRA10", "tipo_desconto": "percentual", "valor": "10",
                 "vale_para": "inteira_e_meia", "acao": "salvar", "ativo_no_form": "1", "ativo": "1"}
        self.client.post(reverse("cupons:editar", args=[c.pk]), dados)
        c.refresh_from_db()
        self.assertEqual(c.situacao, Cupom.Situacao.ATIVO)

    def test_post_sem_o_switch_nao_muda_a_situacao(self):
        self.novo()
        self.assertEqual(Cupom.objects.get(codigo="MOSTRA10").situacao, Cupom.Situacao.ATIVO)

    def test_lote_com_switch_desligado_gera_codigos_pausados(self):
        from cupons.models import LoteCupons
        tela = self.client.get(reverse("cupons:novo_lote"))
        self.assertContains(tela, '<select id="tipo_desconto" name="tipo_desconto">')
        self.assertContains(tela, 'role="switch" name="ativo"')
        r = self.client.post(reverse("cupons:novo_lote"), {
            "eventos": [self.e.pk], "prefixo": "pausa", "quantidade": "3", "tipo_desconto": "percentual", "valor": "50",
            "vale_para": "so_inteira", "acao": "gerar", "ativo_no_form": "1"}, follow=True)
        lote = LoteCupons.objects.get()
        self.assertEqual(set(lote.cupons.values_list("situacao", flat=True)), {Cupom.Situacao.PAUSADO})
        self.assertContains(r, "Os códigos estão pausados")
