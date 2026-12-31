"""Meus ingressos como carteira (revisão do usuário, 30/12/2026): abas, uma ação principal com o menu ⋮,
identificador curto para nomes repetidos, "1 de N" da sessão inteira e reenvio que volta à carteira."""
from django.urls import reverse
from django.utils import timezone

from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos.models import Ingresso, ItemPedido
from tests.test_emissao import Pago


class Carteira(Pago):
    def comprador(self, email="maria@exemplo.test", **kw):  # a 2ª compra é da mesma pessoa
        from contas.models import Usuario

        return Usuario.objects.filter(email=email).first() or super().comprador(email, **kw)

    def participantes(self, pedido, **extra):  # nomes e e-mails diferentes entre os pedidos
        dados = {}
        for item in pedido.itens.order_by("pk"):
            dados[f"nome-{item.pk}"] = f"Participante {item.pk}"
            dados[f"email-{item.pk}"] = f"p{item.pk}@exemplo.test"
        dados.update(extra)
        return self.client.post(reverse("pedidos:participantes", args=[pedido.numero]), dados)

    def pagar(self, inteiras=2, meias=1):  # um aviso do banco por pedido
        pedido = self.ate_pagamento(inteiras, meias)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso(f"ev-{pedido.pk}", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        return pedido

    def setUp(self):
        super().setUp()
        self.p1 = self.pagar(2, 0)
        self.p2 = self.pagar(1, 1)  # outro pedido, mesma sessão
        self.ings = list(Ingresso.objects.filter(item__pedido__in=[self.p1, self.p2])
                         .order_by("item__pedido__criado_em", "item_id"))

    def test_uma_acao_principal_e_o_resto_no_menu(self):
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, "Abrir ingresso", count=4)
        self.assertContains(tela, 'class="menu-acoes" data-menu data-menu-acoes', count=4)
        self.assertContains(tela, "Baixar PDF", count=4)
        self.assertContains(tela, "Reenviar por e-mail", count=4)
        self.assertContains(tela, 'name="voltar" value="meus"', count=4)
        self.assertContains(tela, "Adicionar à agenda", count=1)  # um botão por sessão
        self.assertContains(tela, "4 ingressos disponíveis")
        self.assertContains(tela, 'class="perigo separada"', count=4)  # cancelar, separado

    def test_nome_e_tipo_repetidos_ganham_codigo_curto(self):
        ItemPedido.objects.filter(pk__in=[self.ings[0].item_id, self.ings[2].item_id]).update(participante_nome="Maria Souza")
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, f"· {self.ings[0].codigo_curto[-4:]}")
        self.assertContains(tela, f"· {self.ings[2].codigo_curto[-4:]}")
        self.assertNotContains(tela, f"· {self.ings[1].codigo_curto[-4:]}<")

    def test_ingresso_passa_por_todos_da_sessao(self):
        r = self.client.get(reverse("pedidos:ingresso", args=[self.ings[1].codigo_curto]))
        self.assertContains(r, "2 de 4")
        self.assertContains(r, reverse("pedidos:ingresso", args=[self.ings[2].codigo_curto]))  # do outro pedido
        self.assertContains(r, "data-ingresso-deslizar")
        self.assertContains(r, "Deslize para o lado")

    def test_reenviar_pelo_menu_volta_para_a_carteira(self):
        r = self.client.post(reverse("pedidos:pedido", args=[self.p1.numero]),
                             {"acao": f"reenviar-{self.ings[0].pk}", "voltar": "meus"})
        self.assertRedirects(r, reverse("pedidos:meus_ingressos"))

    def test_abas_e_contagens(self):
        tela = self.client.get(reverse("pedidos:meus_ingressos") + "?aba=cancelados")
        self.assertContains(tela, "Nenhum ingresso cancelado.")
        self.assertContains(tela, "estado-vazio")  # quadro com ícone, como o carrinho vazio (30/12/2026)
        self.assertContains(tela, 'aria-current="page">Cancelados')
        tela = self.client.get(reverse("pedidos:meus_ingressos") + "?aba=qualquer")
        self.assertContains(tela, 'aria-current="page">Próximos <span class="contagem">4</span>')
