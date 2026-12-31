"""Kits do evento (K01, K02, K03) e emitir sem cobrança (HU-160, 161, 162, 163, 164, 167, HU-035)."""
from decimal import Decimal
from types import SimpleNamespace

from django.core import mail
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from contas.models import Perfil
from cupons.models import Cupom
from cupons.servicos import CupomRecusado, validar_para
from eventos import publicacao
from eventos.models import JanelaVenda
from kits import servicos as sv
from kits.models import ItemKit, Kit
from pagamentos.servicos import _efeitos_da_confirmacao
from pedidos.models import ItemPedido, Pedido
from privacidade.models import RegistroAuditoria
from tests.test_compra import Comprador
from tests.test_eventos import membro

FORM = {"nome": "Kit Família", "prefixo": "fam26", "preco": "250,00", "quantidade": "40", "descricao": "",
        "uso": "sem_prazo", "n_itens": "2", "usos-0": "5", "tipo-0": "percentual", "valor-0": "100",
        "usos-1": "10", "tipo-1": "percentual", "valor-1": "20"}


class ComKits(Comprador):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.adm)

    def url(self, nome="kits", *args):
        return reverse(f"eventos:{nome}", args=[self.e.pk, *args])

    def fechar_ingressos(self):
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS).update(
            estado_manual=JanelaVenda.Manual.FECHADA)

    def criar(self, **mudancas):
        dados = {**FORM, **mudancas}
        r = self.client.post(self.url("kit_novo"), {**dados, "acao": "salvar"}, follow=True)
        return r, Kit.objects.filter(evento=self.e).order_by("-pk").first()


class Cadastro(ComKits):
    def test_revisar_e_salvar_kit_com_dois_cupons(self):
        r = self.client.post(self.url("kit_novo"), {**FORM, "acao": "revisar"})
        self.assertContains(r, "Revisão antes de salvar")
        self.assertContains(r, "Cupons · 2 por kit vendido")  # uma linha por cupom (revisão dos kits)
        linha = '<tr><th scope="row">Cupom {}</th><td>{}</td><td>{}</td><td class="kit-cupom-paga">Inteira R$ 80,00 → paga {}</td></tr>'
        self.assertContains(r, linha.format(1, "5 usos", "Ingresso gratuito (100%)", "R$ 0,00"), html=True)
        self.assertContains(r, linha.format(2, "10 usos", "20% de desconto", "R$ 64,00"), html=True)
        self.assertContains(r, "FAM26-XXXXX")
        self.assertContains(r, "Inteira R$ 80,00 → paga R$ 64,00 por uso")
        # 5 × 80 + 10 × 16 = 560
        self.assertContains(r, "R$ 560,00")
        self.assertFalse(Kit.objects.exists())
        r, kit = self.criar()
        self.assertContains(r, "Kit Família salvo")
        self.assertEqual((kit.prefixo_codigo, kit.preco, kit.quantidade_disponivel), ("FAM26", Decimal("250.00"), 40))
        itens = list(kit.itens.values_list("usos", "tipo_desconto", "valor_desconto", "validade"))
        self.assertEqual(itens, [(5, "percentual", Decimal("100.00"), "sem_prazo"), (10, "percentual", Decimal("20.00"), "sem_prazo")])
        self.assertTrue(RegistroAuditoria.objects.filter(acao="kit.criar", evento=self.e).exists())
        r = self.client.get(self.url())
        self.assertContains(r, "Kit Família")
        self.assertContains(r, "<dt>Vendidos</dt><dd>0 de 40")
        self.assertContains(r, "Venda fechada")  # venda de kits do evento fechada

    def test_validacoes(self):
        self.criar()
        r = self.client.post(self.url("kit_novo"), {**FORM, "acao": "revisar", "prefixo": "a!", "preco": "-1",
                                                    "quantidade": "0", "usos-0": "x", "valor-1": "120",
                                                    "venda_inicio": "2027-01-10T10:00", "venda_fim": "2027-01-01T10:00",
                                                    "uso": "entre", "uso_ate": "2099-01-01T10:00"})
        for texto in ("Já existe um kit com este nome neste evento.", "Use de 3 a 8 letras ou números",
                      "Informe o preço do kit", "Informe quantos kits", "Informe os usos em números (0 ou vazio = ilimitado).",
                      "Informe um percentual maior que 0 e até 100.", "O fim da venda do kit precisa ser depois do início.",
                      "O uso não pode terminar depois da última sessão", "Para salvar, corrija:"):
            self.assertContains(r, texto)
        self.assertEqual(Kit.objects.count(), 1)

    def test_adicionar_remover_e_ilimitado(self):
        r = self.client.post(self.url("kit_novo"), {**FORM, "acao": "adicionar"})
        self.assertContains(r, "Cupom 3")
        r = self.client.post(self.url("kit_novo"), {**FORM, "acao": "remover-0"})
        self.assertNotContains(r, "Cupom 2")
        _, kit = self.criar(**{"usos-1": "", "ilimitado-1": "1", "tipo-1": "valor_ingresso", "valor-1": "15,00"})
        self.assertEqual(list(kit.itens.values_list("usos", "tipo_desconto")), [(5, "percentual"), (None, "valor_ingresso")])

    def test_quantidade_zero_ou_vazia_e_ilimitado(self):
        # Sem caixa de marcar: 0 ou vazio na Quantidade = ilimitado (pedido do usuário, 29/12/2026).
        _, kit = self.criar(**{"usos-1": "0", "tipo-1": "valor_ingresso", "valor-1": "15,00"})
        self.assertEqual(list(kit.itens.values_list("usos", flat=True)), [5, None])
        Kit.objects.all().delete()
        _, kit = self.criar(**{"usos-0": "", "usos-1": "10"})
        self.assertEqual(list(kit.itens.values_list("usos", flat=True)), [None, 10])

    def test_desconto_maximo_so_com_valor_que_se_pode_calcular(self):
        inteira = Decimal("50")
        cem = ("percentual", Decimal("100"), 5)
        # Sem desconto definido ou ilimitado, não há máximo: diz o cupom, sem valor parcial.
        itens = [cem, ("a_definir", None, 10)]
        self.assertEqual(sv.desconto_maximo(itens, inteira), "Desconto a definir: Cupom 2 sem desconto definido")
        self.assertEqual(sv.conta_maximo(itens, inteira), ["Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00",
                                                           "Cupom 2: desconto a definir × 10"])
        itens = [cem, ("percentual", Decimal("20"), None), ("valor_ingresso", Decimal("5"), None)]
        self.assertEqual(sv.desconto_maximo(itens, inteira), "Usos ilimitados: Cupons 2 e 3 são ilimitados")
        self.assertIn("Cupom 2: 20% de R$ 50,00 × ilimitado", sv.conta_maximo(itens, inteira))
        itens = [cem, ("valor_ingresso", Decimal("20"), 4)]
        self.assertEqual(sv.desconto_maximo(itens, inteira), "R$ 330,00")
        self.assertEqual(sv.conta_maximo(itens, inteira)[1], "Cupom 2: R$ 20,00 × 4 = R$ 80,00")
        self.assertEqual(sv.conta_maximo([cem], inteira), [])  # um cupom só: a conta repetiria o total
        r = self.client.post(self.url("kit_novo"), {**FORM, "acao": "resumo"})
        self.assertContains(r, "Cupom 1: 100% de R$")

    def test_resumo_nao_calcula_com_cupom_invalido(self):
        # Rodada de teste do resumo (29/12/2026): 150% e quantidade "abc" eram calculados como válidos.
        for mudar, texto in [({"valor-0": "150"}, "Não dá para calcular: confira o desconto do Cupom 1"),
                             ({"valor-0": ""}, "Não dá para calcular: confira o desconto do Cupom 1"),
                             ({"usos-0": "abc"}, "Não dá para calcular: confira a quantidade do Cupom 1")]:
            r = self.client.post(self.url("kit_novo"), {**FORM, **mudar, "acao": "resumo"}, HTTP_HX_REQUEST="true")
            self.assertContains(r, texto)
            # Sem prévia do cupom 1 com valor que a revisão recusaria; o cupom 2, válido, mantém a dele.
            self.assertRegex(r.content.decode(), r'id="previa-0" hx-swap-oob="true" hidden></p>')
            self.assertRegex(r.content.decode(), r'id="previa-1" hx-swap-oob="true">Inteira R\$ [\d.,]+ → paga')

    def test_texto_do_uso_segue_o_padrao_da_venda(self):
        f = SimpleNamespace(uso="entre", uso_de="", uso_ate="20/03/2027 23:00")
        self.assertEqual(sv.texto_uso(f), "Até 20/03/2027 23:00")
        f.uso_de = "01/03/2027 08:00"
        self.assertEqual(sv.texto_uso(f), "01/03/2027 08:00 a 20/03/2027 23:00")
        f.uso_ate = ""
        self.assertEqual(sv.texto_uso(f), "A partir de 01/03/2027 08:00, até o fim da venda de ingressos")
        f.uso = "sem_prazo"
        self.assertEqual(sv.texto_uso(f), "Até o fim da venda de ingressos")

    def test_desconto_a_definir_so_com_ingressos_fechados(self):
        # Sem modelos prontos (pedido do usuário, 29/12/2026): o produtor monta todos os cupons.
        self.assertNotContains(self.client.get(self.url("kit_novo")), "exemplo:")
        # Venda de ingressos aberta: o X vira % a informar.
        r = self.client.post(self.url("kit_novo"), {**FORM, "tipo-1": "a_definir", "valor-1": "", "acao": "revisar"})
        self.assertContains(r, "Desconto a definir: a venda de ingressos deste evento já está aberta; informe o %.")
        self.fechar_ingressos()
        _, kit = self.criar(**{"tipo-1": "a_definir", "valor-1": ""})
        self.assertEqual(kit.itens.last().tipo_desconto, "a_definir")
        self.assertIn("Kit Família com desconto a definir", publicacao.requisitos_venda(self.e, JanelaVenda.Tipo.INGRESSOS))
        lista = self.client.get(self.url())
        self.assertContains(lista, "Desconto pendente")
        # Resolver pendência fica junto ao motivo e leva a definir o desconto do cupom pendente (lote 3).
        item = kit.itens.last()
        self.assertContains(lista, "com desconto a definir.</strong>")
        self.assertContains(lista, reverse("eventos:kit_definir", args=[self.e.pk, kit.pk, item.pk]))
        self.assertContains(lista, "Resolver pendência")

    def test_kit_com_vendas_so_muda_o_nome(self):
        _, kit = self.criar()
        titular = self.comprador()
        sv.emitir_sem_cobranca(kit, titular, self.adm, timezone.now())
        r = self.client.get(self.url("kit_editar", kit.pk))
        self.assertContains(r, "Kit com vendas: só o nome muda.")
        self.assertContains(r, "Sem cobrança")
        r = self.client.post(self.url("kit_editar", kit.pk), {**FORM, "nome": "Kit Família Plus", "preco": "1,00",
                                                               "acao": "salvar"}, follow=True)
        self.assertContains(r, "Nome do kit salvo: Kit Família Plus.")
        kit.refresh_from_db()
        self.assertEqual((kit.nome, kit.preco), ("Kit Família Plus", Decimal("250.00")))

    def test_pausar_retomar_e_duplicar(self):
        _, kit = self.criar()
        self.client.post(self.url(), {"acao": f"pausar-{kit.pk}"})
        kit.refresh_from_db()
        self.assertTrue(kit.pausado)
        self.client.post(self.url(), {"acao": f"retomar-{kit.pk}"})
        kit.refresh_from_db()
        self.assertFalse(kit.pausado)
        r = self.client.post(self.url(), {"acao": f"duplicar-{kit.pk}"}, follow=True)
        self.assertContains(r, "Cópia de Kit Família criado, pausado.")
        copia = Kit.objects.get(duplicado_de=kit)
        self.assertEqual(copia.itens.count(), 2)
        self.assertTrue(copia.pausado)
        self.assertEqual(set(RegistroAuditoria.objects.filter(acao__startswith="kit.").values_list("acao", flat=True)),
                         {"kit.criar", "kit.pausar", "kit.retomar", "kit.duplicar"})

    def test_a_venda_com_janela_aberta(self):
        _, kit = self.criar()
        JanelaVenda.objects.update_or_create(evento=self.e, tipo=JanelaVenda.Tipo.KITS,
                                             defaults={"estado_manual": JanelaVenda.Manual.ABERTA})
        self.assertEqual(sv.a_venda(kit, timezone.now()), (True, ""))
        Kit.objects.filter(pk=kit.pk).update(ocupados=40)
        kit.refresh_from_db()
        self.assertEqual(sv.a_venda(kit, timezone.now()), (False, "Esgotado"))


class Emitir(ComKits):
    def test_emitir_sem_cobranca_gera_cupons_e_envia(self):
        _, kit = self.criar()
        url = self.url("kit_emitir", kit.pk)
        r = self.client.post(url, {"email": "ninguem@exemplo.test"})
        self.assertContains(r, "Não há conta de comprador com este e-mail.")
        titular = self.comprador()
        r = self.client.post(url, {"email": "MARIA@exemplo.test"})
        self.assertContains(r, "Emitir Kit Família para Maria Souza")
        self.assertFalse(Pedido.objects.filter(tipo=Pedido.Tipo.KITS).exists())
        r = self.client.post(url, {"email": "maria@exemplo.test", "confirmar": "1"}, follow=True)
        self.assertContains(r, "Kit Família emitido sem cobrança para Maria Souza")
        p = Pedido.objects.get(tipo=Pedido.Tipo.KITS)
        self.assertEqual((p.origem, p.situacao, p.total, p.desconto, p.emitido_por),
                         (Pedido.Origem.SEM_COBRANCA, Pedido.Situacao.CONFIRMADO, 0, Decimal("250.00"), self.adm))
        cupons = list(Cupom.objects.filter(kit_vendido__pedido=p).order_by("pk"))
        self.assertEqual([(c.limite_usos, c.valor_desconto, c.vale_para, c.titular) for c in cupons],
                         [(5, Decimal("100.00"), "so_inteira", titular), (10, Decimal("20.00"), "so_inteira", titular)])
        self.assertTrue(all(c.codigo.startswith("FAM26-") and len(c.codigo) == 11 for c in cupons))
        self.assertTrue(all(c.eventos.filter(pk=self.e.pk).exists() for c in cupons))
        kit.refresh_from_db()
        self.assertEqual(kit.ocupados, 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(cupons[0].codigo, mail.outbox[0].body)
        self.assertIn("5 usos", mail.outbox[0].body)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="kit.emitir_sem_cobranca").exists())
        r = self.client.get(self.url())
        self.assertContains(r, "1 de 40 <small class=\"apoio\">1 sem cobrança</small>")
        self.assertContains(r, "0 de 5 usos em 1 cupom")

    def test_esgotado_nao_emite(self):
        _, kit = self.criar(quantidade="1")
        titular = self.comprador()
        sv.emitir_sem_cobranca(kit, titular, self.adm, timezone.now())
        with self.assertRaisesMessage(sv.KitRecusado, "Kit Família esgotado"):
            sv.emitir_sem_cobranca(kit, titular, self.adm, timezone.now())
        self.assertEqual(Pedido.objects.filter(tipo=Pedido.Tipo.KITS).count(), 1)

    def test_pagamento_confirmado_gera_cupons_uma_vez(self):
        _, kit = self.criar()
        titular = self.comprador()
        agora = timezone.now()
        p = Pedido.objects.create(numero=987654, tipo=Pedido.Tipo.KITS, comprador=titular, situacao=Pedido.Situacao.CONFIRMADO,
                                  reserva_expira_em=agora, subtotal=kit.preco, total=kit.preco, confirmado_em=agora)
        item = ItemPedido.objects.create(pedido=p, tipo=ItemPedido.Tipo.KIT, kit=kit, preco_unitario=kit.preco,
                                         valor_final=kit.preco)
        with self.captureOnCommitCallbacks(execute=True), transaction.atomic():
            _efeitos_da_confirmacao(p.pk)
        self.assertEqual(Cupom.objects.filter(kit_vendido=item).count(), 2)
        sv.gerar_cupons(item)
        self.assertEqual(Cupom.objects.filter(kit_vendido=item).count(), 2)
        self.assertEqual(len(mail.outbox), 1)

    def test_cupom_de_kit_so_na_inteira(self):
        _, kit = self.criar()
        _, cupons, _ = sv.emitir_sem_cobranca(kit, self.comprador(), self.adm, timezone.now())
        inteira = SimpleNamespace(sessao=self.sessao, tipo_entrada=self.inteira, tipo_ingresso_id=self.tipo.pk)
        meia = SimpleNamespace(sessao=self.sessao, tipo_entrada=self.meia, tipo_ingresso_id=self.tipo.pk)
        validar_para(cupons[0], inteira, self.adm, timezone.now())
        with self.assertRaisesMessage(CupomRecusado, "Cupom não disponível para esta compra"):
            validar_para(cupons[0], meia, self.adm, timezone.now())


class Definir(ComKits):
    def test_definir_desconto_ativa_cupons_e_libera_a_venda(self):
        self.fechar_ingressos()
        _, kit = self.criar(**{"tipo-1": "a_definir", "valor-1": ""})
        titular = self.comprador()
        _, cupons, _ = sv.emitir_sem_cobranca(kit, titular, self.adm, timezone.now())
        self.assertEqual([c.situacao for c in cupons], ["ativo", "a_definir"])
        self.assertIn("5 usos", mail.outbox[0].body)
        self.assertIn("desconto a definir", mail.outbox[0].body)
        self.assertFalse(Cupom.objects.reservar_uso(cupons[1].pk))  # a definir não usa
        item = kit.itens.get(tipo_desconto="a_definir")
        url = self.url("kit_definir", kit.pk, item.pk)
        r = self.client.get(url)
        self.assertContains(r, "Muda: 1 cupom já gerado (10 usos)")
        r = self.client.post(url, {"outro": "120"})
        self.assertContains(r, "Escolha um percentual inteiro de 1 a 100.")
        r = self.client.post(url, {"valor": "20"})
        self.assertContains(r, "Definir 20% em cada uso?")
        self.assertContains(r, "Inteira R$ 80,00 → paga R$ 64,00 por uso")
        r = self.client.post(url, {"valor": "20", "confirmar": "1"}, follow=True)
        self.assertContains(r, "Desconto definido: 20% em 1 cupons do Kit Família.")
        cupons[1].refresh_from_db()
        self.assertEqual((cupons[1].situacao, cupons[1].tipo_desconto, cupons[1].valor_desconto),
                         ("ativo", "percentual", Decimal("20.00")))
        item.refresh_from_db()
        self.assertEqual((item.tipo_desconto, item.desconto_definido_por), ("percentual", self.adm))
        self.assertEqual(publicacao.requisitos_venda(self.e, JanelaVenda.Tipo.INGRESSOS), [])
        self.assertIn("foi definido: 20%", mail.outbox[-1].body)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="kit.definir_desconto").exists())
        # Já definido: volta à lista.
        r = self.client.get(url, follow=True)
        self.assertContains(r, "O desconto deste cupom já foi definido.")


class Perfis(ComKits):
    def test_financeiro_so_ve_portaria_nao_entra(self):
        _, kit = self.criar()
        self.client.force_login(membro("fin@expressar.test", Perfil.FINANCEIRO))
        r = self.client.get(self.url())
        self.assertContains(r, "Kit Família")
        self.assertNotContains(r, "Emitir sem cobrança")
        self.assertEqual(self.client.post(self.url(), {"acao": f"pausar-{kit.pk}"}).status_code, 403)
        self.assertEqual(self.client.get(self.url("kit_novo")).status_code, 403)
        self.client.force_login(membro("port@expressar.test", Perfil.PORTARIA))
        self.assertEqual(self.client.get(self.url()).status_code, 403)

    def test_aba_kits_no_painel(self):
        r = self.client.get(reverse("eventos:painel", args=[self.e.pk]))
        self.assertContains(r, self.url())
        r = self.client.get(self.url())
        self.assertContains(r, "Nenhum kit cadastrado neste evento.")
        self.assertIsNotNone(ItemKit)
        # Aba Kits e cupons, com Kits e Cortesias; o total de lugares do topo não é apagado pela contagem de kits.
        self.assertContains(r, "Kits e cupons")
        self.assertContains(r, reverse("eventos:cortesias", args=[self.e.pk]))
        self.assertGreater(r.context["lugares"]["capacidade"], 0)
