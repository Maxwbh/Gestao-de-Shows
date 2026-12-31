"""Cupom de kit na compra de ingressos (HU-165): vários cupons no mesmo pedido, só na Inteira, um por ingresso."""
from django.urls import reverse
from django.utils import timezone

from cupons.models import Cupom, UsoCupom
from eventos.models import JanelaVenda
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos.models import ItemCarrinho, Pedido
from tests.test_kits_compra import ComKitAVenda


class CupomDeKitNaCompra(ComKitAVenda):
    def setUp(self):
        super().setUp()
        pedido = self.reservar(1)
        self.client.post(reverse("pedidos:kit_pedido", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-kit", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        self.cupons = list(Cupom.objects.filter(kit_vendido__pedido=pedido).order_by("pk"))
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS).update(estado_manual=JanelaVenda.Manual.ABERTA)

    def aplicar(self, cupom):
        return self.client.post(reverse("pedidos:carrinho"), {"acao": "cupom", "codigo": cupom.codigo}, follow=True)

    def no_ingresso(self, item, cupom):
        return self.client.post(reverse("pedidos:carrinho"), {"acao": f"cupom-no-{item.pk}", f"codigo-{item.pk}": cupom.codigo},
                                follow=True)

    def tirar(self, item):
        return self.client.post(reverse("pedidos:carrinho"), {"acao": f"tirar-do-ingresso-{item.pk}"}, follow=True)

    def test_cenario_de_referencia_um_cupom_por_ingresso(self):
        """Plano de UX, D3: 5 Inteiras de R$ 80,00; 100% em 3, 20% no 4º, o 5º sem cupom = R$ 144,00 (4 de 5)."""
        cem, vinte = self.cupons
        Cupom.objects.filter(pk=cem.pk).update(usos_feitos=2)  # restam 3 usos de 100%
        self.adicionar(5, 0)
        itens = list(ItemCarrinho.objects.filter(carrinho__usuario=self.maria).order_by("pk"))
        r = self.aplicar(cem)
        self.assertContains(r, "Aplicar a todos os ingressos elegíveis")
        self.assertContains(r, f"Cupom {cem.codigo.upper()} aplicado a 3 ingressos.")
        self.assertContains(r, "Usa 3 de 3 usos restantes · saldo depois da compra: 0")
        r = self.no_ingresso(itens[3], vinte)
        self.assertContains(r, f"Cupom {vinte.codigo.upper()} aplicado neste ingresso.")
        self.assertContains(r, "4 de 5 ingressos com desconto")
        self.assertContains(r, "R$ 144,00")
        self.assertContains(r, "Usa 1 de 10 usos restantes · saldo depois da compra: 9")
        self.assertContains(r, "Remover desconto deste ingresso")
        self.assertContains(r, "Remover do pedido")
        # Sem usos para o 5º: o mesmo código de 100% é recusado nele, com o saldo.
        r = self.no_ingresso(itens[4], cem)
        self.assertContains(r, "O cupom não tem mais usos para este ingresso (restam 0).")
        # Remover o desconto do 4º: R$ 160,00 e 3 de 5.
        r = self.tirar(itens[3])
        self.assertContains(r, "Desconto removido deste ingresso")
        self.assertContains(r, "3 de 5 ingressos com desconto")
        self.assertContains(r, "R$ 160,00")
        self.assertContains(r, "Sem cupom: você tirou o desconto deste ingresso")
        # "Aplicar a todos" não devolve o cupom ao 4º; aplicar nele, sim.
        r = self.aplicar(vinte)
        self.assertContains(r, f"Cupom {vinte.codigo.upper()} aplicado a 1 ingresso.")
        self.assertEqual(ItemCarrinho.objects.get(pk=itens[3].pk).codigo_cupom, "")
        self.tirar(itens[4])
        r = self.aplicar(vinte)
        self.assertContains(r, "Os ingressos sem cupom ficaram sem desconto porque você tirou o cupom deles")
        self.no_ingresso(itens[3], vinte)
        r = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(r, "4 de 5 ingressos com desconto")
        self.assertContains(r, "R$ 144,00")
        self.carrinho(acao="continuar")
        pedido = Pedido.objects.filter(comprador=self.maria, tipo=Pedido.Tipo.INGRESSOS).get()
        self.assertEqual((pedido.subtotal, pedido.desconto, pedido.total), (400, 256, 144))
        usos = UsoCupom.objects.filter(pedido=pedido).exclude(situacao="devolvido")
        self.assertEqual((usos.filter(cupom=cem).count(), usos.filter(cupom=vinte).count()), (3, 1))
        # O 5º segue sem cupom no Pagamento: "Aplicar a todos" não o alcança.
        self.assertEqual([i.sem_cupom for i in pedido.itens.order_by("pk")], [False, False, False, False, True])

    def test_dois_cupons_no_mesmo_ingresso_e_remover_do_pedido(self):
        cem, vinte = self.cupons
        self.adicionar(2, 0)
        itens = list(ItemCarrinho.objects.filter(carrinho__usuario=self.maria).order_by("pk"))
        self.no_ingresso(itens[0], cem)
        r = self.no_ingresso(itens[0], vinte)
        self.assertContains(r, f"este ingresso já tem o cupom {cem.codigo}")
        self.assertEqual(ItemCarrinho.objects.get(pk=itens[0].pk).codigo_cupom, cem.codigo)
        self.aplicar(cem)
        r = self.client.post(reverse("pedidos:carrinho"), {"acao": f"tirar-cupom-{cem.codigo}"}, follow=True)
        self.assertContains(r, "removido do pedido (2 ingressos)")
        self.assertFalse(ItemCarrinho.objects.filter(carrinho__usuario=self.maria).exclude(codigo_cupom="").exists())
        self.assertFalse(ItemCarrinho.objects.filter(carrinho__usuario=self.maria, sem_cupom=True).exists())

    def test_dois_cupons_do_kit_no_mesmo_pedido(self):
        cem, vinte = self.cupons
        self.assertEqual((cem.titular, cem.vale_para, cem.limite_usos), (self.maria, "so_inteira", 5))
        Cupom.objects.filter(pk=cem.pk).update(usos_feitos=2)  # restam 3 usos de 100%
        self.adicionar(5, 0)
        r = self.aplicar(cem)
        self.assertContains(r, f"Cupom {cem.codigo.upper()} aplicado a 3 ingressos.")
        r = self.aplicar(vinte)
        self.assertContains(r, f"Cupom {vinte.codigo.upper()} aplicado a 2 ingressos.")
        self.assertContains(r, "5 de 5 ingressos com desconto")
        self.carrinho(acao="continuar")
        pedido = Pedido.objects.filter(comprador=self.maria, tipo=Pedido.Tipo.INGRESSOS).get()
        # 5 × R$ 80,00 = R$ 400,00; 3 grátis (R$ 240,00) + 2 × 20% (R$ 32,00) = R$ 272,00 de desconto.
        self.assertEqual((pedido.subtotal, pedido.desconto, pedido.total), (400, 272, 128))
        self.assertEqual(UsoCupom.objects.filter(pedido=pedido).exclude(situacao="devolvido").count(), 5)
        cem.refresh_from_db()
        self.assertEqual(cem.usos_feitos, 5)

    def test_cupom_de_kit_nao_vale_na_meia(self):
        self.adicionar(0, 1)
        r = self.aplicar(self.cupons[0])
        self.assertContains(r, "Cupom não disponível para esta compra: vale só na Inteira")

    def test_meia_nao_recebe_sugestao_do_cupom_de_kit(self):
        """Teste como comprador (30/12/2026): "Usar CÓDIGO neste ingresso" aparecia na Meia e era recusado ao clicar."""
        cem = self.cupons[0]
        self.adicionar(1, 1)
        inteira, meia = ItemCarrinho.objects.filter(carrinho__usuario=self.maria).order_by("tipo_entrada__eh_meia_entrada", "pk")
        self.no_ingresso(inteira, cem)
        r = self.client.get(reverse("pedidos:carrinho"))
        self.assertNotContains(r, f'<input type="hidden" name="codigo-{meia.pk}" value="{cem.codigo}">')
        # No Pagamento, a mesma regra.
        self.carrinho(acao="continuar")
        pedido = Pedido.objects.filter(comprador=self.maria, tipo=Pedido.Tipo.INGRESSOS).get()
        self.participantes(pedido, **{"aceite-politicas": "1"})
        r = self.client.get(reverse("pedidos:pagamento", args=[pedido.numero]))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, f'<span class="item-cupom-codigo">{cem.codigo}</span>')
        self.assertNotContains(r, f"Usar {cem.codigo} neste ingresso")
        # Pagamento no padrão do carrinho (30/12/2026): selo, + Cupom numa janela e ⓧ na linha do cupom.
        meia_no_pedido = pedido.itens.get(tipo="ingresso", tipo_entrada__eh_meia_entrada=True)
        self.assertContains(r, f'popovertarget="cupom-item-{meia_no_pedido.pk}"')
        self.assertContains(r, 'title="Remover o cupom deste ingresso"')
        self.assertContains(r, 'placeholder="Código"')

    def test_linha_do_carrinho_com_cupom_e_meia(self):
        """Carrinho (pedido do usuário, 30/12/2026): cupom numa linha com ⓧ, lixeira só com ícone, ⓘ da meia no Resumo
        e + Cupom (numa janela) também na meia."""
        self.adicionar(1, 1)
        inteira, meia = ItemCarrinho.objects.filter(carrinho__usuario=self.maria).order_by("tipo_entrada__eh_meia_entrada", "pk")
        self.no_ingresso(inteira, self.cupons[0])
        r = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(r, f'value="tirar-do-ingresso-{inteira.pk}" title="Remover o cupom deste ingresso"')
        self.assertContains(r, f'value="remover-{meia.pk}" class="botao-icone perigo-suave"')
        self.assertContains(r, f'popovertarget="cupom-item-{meia.pk}"')  # + Cupom em qualquer ingresso pago, numa janela
        self.assertContains(r, 'class="meia-resumo"', count=1)
        self.assertNotContains(r, f'ajuda-meia-{meia.pk}')

    def test_ingresso_de_zero_nao_recebe_cupom(self):
        """Decisão do usuário (30/12/2026): só o ingresso de R$ 0,00 não aceita cupom; não aparece + Cupom nele."""
        from cadastros.models import TipoEntrada

        gratuito = TipoEntrada.objects.create(nome="Criança de colo", regra_preco="gratuito", categoria="crianca")
        self.tipo.tipos_entrada.add(gratuito)
        self.client.post(reverse("pedidos:adicionar", args=[self.e.slug]), {"sessao": self.sessao.pk, f"q-{self.tipo.pk}-{gratuito.pk}": 1})
        item = ItemCarrinho.objects.get(carrinho__usuario=self.maria, tipo_entrada=gratuito)
        r = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(r, "R$ 0,00")
        self.assertNotContains(r, f'popovertarget="cupom-item-{item.pk}"')
        r = self.no_ingresso(item, self.cupons[0])
        self.assertContains(r, "Ingresso gratuito não recebe cupom")
        item.refresh_from_db()
        self.assertEqual(item.codigo_cupom, "")

    def test_ingresso_elegivel_recebe_sugestao(self):
        cem = self.cupons[0]
        self.adicionar(2, 0)
        primeira, segunda = ItemCarrinho.objects.filter(carrinho__usuario=self.maria).order_by("pk")
        self.no_ingresso(primeira, cem)
        r = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(r, f'<input type="hidden" name="codigo-{segunda.pk}" value="{cem.codigo}">')


class MelhoriaDoCarrinho31(CupomDeKitNaCompra):
    """Melhoria 1 da 3.1ª revisão (aprovada pelo usuário): aplicação automática, com troca do ingresso beneficiado.

    Exemplo do usuário: 6 Inteiras de R$ 80,00 e 5 gratuidades → Ingressos 1–5 a R$ 0,00, o 6º a R$ 80,00, total R$ 80,00."""

    def test_exemplo_do_usuario_e_troca_do_beneficio(self):
        cem = self.cupons[0]
        self.adicionar(6, 0)
        itens = list(ItemCarrinho.objects.filter(carrinho__usuario=self.maria).order_by("pk"))
        r = self.aplicar(cem)
        self.assertContains(r, f"Cupom {cem.codigo.upper()} aplicado a 5 ingressos.")
        self.assertContains(r, "5 de 6 ingressos com desconto")
        self.assertContains(r, "R$ 80,00")
        self.assertEqual([i.codigo_cupom for i in ItemCarrinho.objects.filter(pk__in=[x.pk for x in itens]).order_by("pk")],
                         [cem.codigo] * 5 + [""])
        # Desmarcar o 2º libera um uso, que o 6º pode receber; o total volta a R$ 80,00 sem dois descontos num ingresso.
        r = self.tirar(itens[1])
        self.assertContains(r, "R$ 160,00")
        self.assertContains(r, f'<input type="hidden" name="codigo-{itens[5].pk}" value="{cem.codigo}">')
        r = self.no_ingresso(itens[5], cem)
        self.assertContains(r, "5 de 6 ingressos com desconto")
        self.assertContains(r, "R$ 80,00")
        r = self.no_ingresso(itens[5], self.cupons[1])
        self.assertContains(r, "5 de 6 ingressos com desconto")  # o 6º já tem cupom: o segundo não soma
        # A escolha segue para o Pagamento.
        self.carrinho(acao="continuar")
        pedido = Pedido.objects.filter(comprador=self.maria, tipo=Pedido.Tipo.INGRESSOS).get()
        com_desconto = [bool(UsoCupom.objects.filter(item=i).exclude(situacao="devolvido").exists())
                        for i in pedido.itens.filter(tipo="ingresso").order_by("pk")]
        self.assertEqual(com_desconto, [True, False, True, True, True, True])
