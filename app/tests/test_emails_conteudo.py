"""Conteúdo dos e-mails de compra (revisão de 29/12/2026, EM-03, EM-04 e EM-06)."""
from decimal import Decimal

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from comunicacao import lembretes
from comunicacao import modelos as md
from comunicacao.models import ModeloEmail
from cupons.models import Cupom
from eventos.models import JanelaVenda
from kits.servicos import enviar_cupons
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from tests.test_kits_compra import ComKitAVenda
from tests.test_participantes_por_evento import DoisEventos

C = ModeloEmail.Codigo


class CuponsConformeAVenda(ComKitAVenda):
    def pagar(self):
        pedido = self.reservar()
        self.client.post(reverse("pedidos:kit_pedido", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-c", cobranca.id_externo, Decimal("250"), {}, timezone.now())
        return pedido

    def test_venda_fechada_nao_oferece_compra(self):
        self.pagar()
        corpo = mail.outbox[0].body
        self.assertNotIn("Usar cupom", corpo)
        self.assertIn("Avisaremos por e-mail quando você puder usar os cupons.", corpo)
        self.assertIn("100% de desconto na Inteira (gratuito) · 5 usos", corpo)
        self.assertIn("20% de desconto na Inteira · 10 usos", corpo)

    def test_venda_aberta_link_so_no_cupom_usavel_e_saldo_no_singular(self):
        pedido = self.pagar()
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS).update(estado_manual=JanelaVenda.Manual.ABERTA)
        primeiro, segundo = Cupom.objects.filter(kit_vendido__pedido=pedido).order_by("pk")
        Cupom.objects.filter(pk=primeiro.pk).update(situacao=Cupom.Situacao.DESCONTO_A_DEFINIR)
        Cupom.objects.filter(pk=segundo.pk).update(usos_feitos=9)
        mail.outbox.clear()
        enviar_cupons(pedido.pk, reenvio="t1")
        corpo = mail.outbox[0].body
        self.assertNotIn(f"?cupom={primeiro.codigo}", corpo)  # nenhum link aplica o código que não vale
        self.assertIn("O desconto deste cupom ainda será informado por e-mail.", corpo)
        self.assertIn(f"- {segundo.codigo}: 20% de desconto na Inteira · 1 uso disponível\n  Usar cupom {segundo.codigo}:", corpo)
        self.assertIn(f"?cupom={segundo.codigo}", corpo)
        self.assertNotIn("1 usos", corpo)


class PedidoCompletoNoLembrete(DoisEventos):
    def test_resume_os_dois_eventos_e_o_total(self):
        self.adicionar(1, 0)
        self.na_mostra(self.s1, self.inteira)
        self.na_mostra(self.s2, self.inteira)
        pedido = self.pedido()
        self.assertTrue(lembretes._compra(pedido).startswith("3 ingressos · "))
        itens = lembretes._itens(pedido)  # uma linha por evento, com a quantidade
        self.assertIn("- Festival Expressar 2026 · 1 ingresso", itens)
        self.assertIn("- Mostra Expressar · 2 ingressos", itens)


class ObrigatoriasDoModelo(ComKitAVenda):
    def test_nao_salva_confirmacao_sem_link_do_ingresso(self):
        md.garantir_todos()
        m = ModeloEmail.objects.get(codigo=C.CONFIRMACAO_PEDIDO)
        erros = md.salvar(m, m.nome, m.assunto, m.corpo.replace("{link_ingresso}", ""), None)
        self.assertIn("{link_ingresso}", erros["obrigatorias"])
        self.assertEqual(md.salvar(m, m.nome, m.assunto, m.corpo, None), {})

    def test_previa_do_kit_nao_poe_horario_dos_portoes(self):
        ex = md.exemplo(C.CUPONS_DO_KIT)
        self.assertIn("venda de ingressos", ex["abertura"])
        self.assertNotEqual(ex["abertura"], "15:30")
        self.assertEqual(md.exemplo(C.CONFIRMACAO_PEDIDO)["abertura"], "15:30")
