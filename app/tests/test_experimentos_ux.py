"""Experimentos da revisão de UX de 28/12/2026: UX-014 (modos da Portaria) e UX-017 (onde o cupom entra)."""
from django.urls import reverse

from pedidos.models import ItemCarrinho
from tests.test_checkin import ComIngressos
from tests.test_cupom_de_kit_na_compra import CupomDeKitNaCompra
from tests.test_cupons_gestao import ComCupons


class EscolherIngressosNoCarrinho(CupomDeKitNaCompra):
    """UX-017: a escolha fica junto de Aplicar e o resultado mostra o alcance e o total."""

    def escolher(self, cupom, itens):
        return self.client.post(reverse("pedidos:carrinho"), {"acao": "cupom", "codigo": cupom.codigo, "escolher": "1",
                                                              "itens": [str(i.pk) for i in itens]}, follow=True)

    def test_exemplo_da_hu_165_com_escolha_mostra_4_de_5_e_o_total(self):
        cem, vinte = self.cupons
        self.adicionar(5, 0)
        itens = list(ItemCarrinho.objects.filter(carrinho__usuario=self.maria).order_by("pk"))
        tela = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(tela, "Escolher os ingressos")
        self.assertContains(tela, 'name="itens"', count=5)
        r = self.escolher(cem, itens[:3])
        self.assertContains(r, f"Cupom {cem.codigo.upper()} aplicado a 3 ingressos. Agora 3 de 5 ingressos com desconto")
        r = self.escolher(vinte, itens[3:4])
        self.assertContains(r, f"Cupom {vinte.codigo.upper()} aplicado a 1 ingresso. "
                               "Agora 4 de 5 ingressos com desconto · total R$ 144,00.")
        self.assertContains(r, f'<strong>{vinte.codigo}</strong><small class="apoio">')
        self.assertEqual(ItemCarrinho.objects.get(pk=itens[4].pk).codigo_cupom, "")
        # Tirar só um desconto recalcula e mantém os demais.
        r = self.tirar(itens[3])
        self.assertContains(r, "3 de 5 ingressos com desconto")
        self.assertContains(r, "R$ 160,00")
        self.assertEqual([bool(i.codigo_cupom) for i in ItemCarrinho.objects.filter(pk__in=[x.pk for x in itens]).order_by("pk")],
                         [True, True, True, False, False])

    def test_sem_marcar_nenhum_nao_aplica(self):
        self.adicionar(2, 0)
        r = self.escolher(self.cupons[1], [])
        self.assertContains(r, "Marque pelo menos um ingresso para receber o cupom.")
        self.assertFalse(ItemCarrinho.objects.exclude(codigo_cupom="").exists())

    def test_ingresso_de_onde_tirou_o_cupom_vem_desmarcado_e_entra_se_marcar(self):
        """Marcado por padrão é só o que "Aplicar a todos" pegaria; marcar um ingresso de onde tirou o cupom vale."""
        vinte = self.cupons[1]
        self.adicionar(3, 0)
        itens = list(ItemCarrinho.objects.filter(carrinho__usuario=self.maria).order_by("pk"))
        self.aplicar(vinte)
        self.tirar(itens[1])
        self.tirar(itens[2])
        tela = self.client.get(reverse("pedidos:carrinho"))
        self.assertContains(tela, f'name="itens" value="{itens[1].pk}">')  # sem "checked"
        self.assertContains(tela, f'name="itens" value="{itens[2].pk}">')
        r = self.escolher(vinte, [itens[1]])
        self.assertContains(r, "aplicado a 1 ingresso. Agora 2 de 3 ingressos com desconto")
        self.assertTrue(ItemCarrinho.objects.get(pk=itens[1].pk).codigo_cupom)
        self.assertFalse(ItemCarrinho.objects.get(pk=itens[2].pk).codigo_cupom)


class EscolherIngressosNoPagamento(ComCupons):
    def test_aplicar_so_nos_marcados_e_ver_o_total(self):
        pedido = self.ate_pagamento(3, 0)
        self.cupom("ALUNOS20", valor_desconto=20)
        url = reverse("pedidos:pagamento", args=[pedido.numero])
        itens = list(pedido.itens.filter(tipo="ingresso").order_by("pk"))
        tela = self.client.get(url)
        self.assertContains(tela, "Escolher os ingressos")
        r = self.client.post(url, {"acao": "cupom", "codigo": "ALUNOS20", "escolher": "1", "itens": [itens[2].pk]}, follow=True)
        self.assertContains(r, "Cupom ALUNOS20 aplicado a 1 ingresso. Agora 1 de 3 ingressos com desconto · total R$ 224,00.")
        self.assertContains(r, '<span class="item-cupom-codigo">ALUNOS20</span>')  # na linha do ingresso; o resumo não repete
        pedido.refresh_from_db()
        self.assertEqual(pedido.total, 224)
        r = self.client.post(url, {"acao": "cupom", "codigo": "ALUNOS20", "escolher": "1"}, follow=True)
        self.assertContains(r, "Marque pelo menos um ingresso para receber o cupom.")


class ModosDaPortaria(ComIngressos):
    """UX-014: no modo Câmera o campo não recebe foco (o teclado não cobre a câmera); no Leitor, recebe."""

    def setUp(self):
        super().setUp()
        self.entrar()

    def test_modo_leitor_por_padrao_com_foco_no_campo(self):
        tela = self.client.get(reverse("portaria:ler", args=[self.e.pk]))
        self.assertContains(tela, 'data-modos hidden')  # os modos só aparecem com câmera (JavaScript)
        self.assertContains(tela, "autofocus")
        self.assertContains(tela, 'data-modo="leitor" aria-pressed="true"')

    def test_modo_camera_guardado_no_aparelho_tira_o_foco_do_campo(self):
        self.client.cookies["portaria_modo"] = "camera"
        tela = self.client.get(reverse("portaria:ler", args=[self.e.pk]))
        self.assertNotContains(tela, "autofocus")
        self.assertContains(tela, 'data-modo="camera" aria-pressed="true"')
        self.assertContains(tela, "Digitar o código")
        # Digitar continua valendo no modo Câmera (câmera negada ou sem câmera).
        r = self.ler(self.inteira1.codigo_curto, chave="k-cam")
        self.assertContains(r, "Entrada liberada")
        self.assertNotContains(r, "autofocus")
