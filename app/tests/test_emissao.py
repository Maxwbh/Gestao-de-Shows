"""Marco 1, emissão e entrega: QR assinado, PDF, e-mail por participante,
falhas registradas e reprocessamento (HU-056, HU-060, HU-121, HU-122)."""
import re
from datetime import timedelta
from decimal import Decimal
from unittest import mock

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from comunicacao.models import EnvioEmail, ModeloEmail
from cupons.models import Cupom
from eventos.models import Sessao
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos import emissao
from pedidos.models import Ingresso
from pedidos.tasks import emitir_pedido, retomar_emissoes
from tests.test_compra import Comprador


class CodigoEQr(Comprador):
    def test_qr_assinado_nao_adivinhavel(self):
        codigo = emissao.novo_codigo()
        self.assertEqual(len(codigo), 8)
        self.assertTrue(set(codigo) <= set(emissao.ALFABETO))
        token = emissao.token_qr(codigo)
        self.assertEqual(emissao.verificar_qr(token), codigo)
        self.assertIsNone(emissao.verificar_qr(token[:-1] + ("0" if token[-1] != "0" else "1")))
        self.assertIsNone(emissao.verificar_qr(f"GS1.OUTRO123.{token.split('.')[2]}"))
        self.assertIsNone(emissao.verificar_qr("qualquer coisa"))

    def test_modelo_de_email_criado_na_instalacao(self):
        modelo = ModeloEmail.objects.get(codigo=ModeloEmail.Codigo.CONFIRMACAO_PEDIDO)
        self.assertTrue(modelo.sistema)
        self.assertIn("{link_ingresso}", modelo.corpo)


class Pago(Comprador):
    """Pedido de 2 Inteiras + 1 Meia pago com Pix; a confirmação dispara a emissão depois do commit."""

    def pagar(self, inteiras=2, meias=1):
        pedido = self.ate_pagamento(inteiras, meias)
        self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-1", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        return pedido

    def ingressos(self, pedido):
        return list(Ingresso.objects.filter(item__pedido=pedido).order_by("item_id"))


class Emissao(Pago):

    def test_emite_e_envia_um_email_por_participante(self):
        pedido = self.pagar()
        ingressos = self.ingressos(pedido)
        self.assertEqual({i.situacao for i in ingressos}, {"disponivel"})
        self.assertTrue(all(i.emitido_em for i in ingressos))
        self.assertEqual([i.codigo_curto for i in ingressos], [emissao.verificar_qr(i.qr_token) for i in ingressos])
        self.assertEqual(sorted(m.to[0] for m in mail.outbox), ["maria@exemplo.test", "p1@exemplo.test", "p2@exemplo.test",
                                                                 "p3@exemplo.test"])  # 3 ingressos + o resumo do comprador
        meia = next(m for m in mail.outbox if m.to == ["p3@exemplo.test"])
        # Assunto curto: nome abreviado, data e hora da sessão e o pedido (2ª revisão dos e-mails).
        self.assertRegex(meia.subject, r"^Ingresso de Participante 3 · \d\d/\d\d às \d\dh(\d\d)? · #\d+$")
        self.assertEqual(len({m.subject for m in mail.outbox}), 4, [m.subject for m in mail.outbox])
        resumo = next(m for m in mail.outbox if m.to == ["maria@exemplo.test"])
        self.assertIn("Festival Expressar 2026\n- ", resumo.body)
        self.assertIn(" · 3 ingressos", resumo.body)
        self.assertIn("Dúvidas? Entre em contato com a produtora", meia.body)
        self.assertNotIn("Responda este e-mail", meia.body)
        self.assertIn("Leve o documento para a conferência na entrada (Meia-entrada estudante):", meia.body)
        nome, conteudo, tipo = meia.attachments[0]
        self.assertEqual((nome, tipo), (f"ingresso-{ingressos[2].codigo_curto}.pdf", "application/pdf"))
        self.assertTrue(conteudo.startswith(b"%PDF"))
        self.assertEqual(EnvioEmail.objects.filter(pedido=pedido, situacao="enviado").count(), 4)  # 3 ingressos + o resumo

    def test_repetir_nao_manda_de_novo_nem_muda_o_qr(self):
        pedido = self.pagar(1, 0)
        antes = self.ingressos(pedido)[0]
        emitir_pedido(pedido.pk)
        retomar_emissoes()
        depois = self.ingressos(pedido)[0]
        self.assertEqual((depois.codigo_curto, depois.qr_token), (antes.codigo_curto, antes.qr_token))
        self.assertEqual(len(mail.outbox), 2)  # o ingresso e o resumo, uma vez cada

    def test_falha_no_email_fica_registrada_e_a_varredura_reenvia(self):
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("SMTP fora do ar")):
            pedido = self.pagar(1, 0)
        ing = self.ingressos(pedido)[0]
        self.assertEqual(ing.situacao, "disponivel")
        envio = EnvioEmail.objects.get(ingresso=ing)
        self.assertEqual((envio.situacao, envio.tentativas, envio.erro), ("falhou", 1, "OSError: SMTP fora do ar"))
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, "Não conseguimos enviar o e-mail para")
        self.assertContains(tela, "Tentaremos enviar novamente em alguns minutos")
        self.assertContains(tela, "Abrir ingresso")
        self.assertContains(self.client.get(reverse("pedidos:pedido", args=[pedido.numero])), "Tentaremos enviar novamente")
        EnvioEmail.objects.filter(pk=envio.pk).update(tentativas=5)
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, "Não vamos tentar de novo")
        EnvioEmail.objects.filter(pk=envio.pk).update(tentativas=1)
        self.assertEqual(retomar_emissoes(), {"emitidos": 0, "reenviados": 1})
        envio.refresh_from_db()
        self.assertEqual((envio.situacao, envio.tentativas), ("enviado", 2))
        self.assertEqual(len(mail.outbox), 1)

    def test_falha_na_emissao_e_retomada_com_o_mesmo_qr(self):
        with mock.patch("pedidos.emissao.pdf", side_effect=ValueError("fonte")):
            pedido = self.pagar(1, 0)
        ing = self.ingressos(pedido)[0]
        self.assertEqual((ing.situacao, ing.erro_emissao, ing.tentativas_emissao), ("falha", "ValueError: fonte", 1))
        self.assertEqual(len(mail.outbox), 0)
        self.assertContains(self.client.get(reverse("pedidos:meus_ingressos")), "Emitindo ingresso")
        # A varredura só pega o que está parado há 2 minutos.
        self.assertEqual(retomar_emissoes()["emitidos"], 0)
        Ingresso.objects.filter(pk=ing.pk).update(atualizado_em=timezone.now() - timedelta(minutes=3))
        self.assertEqual(retomar_emissoes()["emitidos"], 1)
        novo = Ingresso.objects.get(pk=ing.pk)
        self.assertEqual((novo.situacao, novo.erro_emissao, novo.qr_token), ("disponivel", "", ing.qr_token))
        self.assertEqual(len(mail.outbox), 1)

    def test_fila_fora_do_ar_nao_desfaz_a_confirmacao(self):
        with mock.patch("pedidos.tasks.emitir_pedido.delay", side_effect=ConnectionError("redis")):
            pedido = self.pagar(1, 0)
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, "confirmado")
        ing = self.ingressos(pedido)[0]
        self.assertEqual(ing.situacao, "emitindo")
        Ingresso.objects.filter(pk=ing.pk).update(atualizado_em=timezone.now() - timedelta(minutes=3))
        self.assertEqual(retomar_emissoes()["emitidos"], 1)

    def test_pedido_gratuito_tambem_emite(self):
        cupom = Cupom.objects.create(codigo="CORTESIA", origem="promocional", tipo_desconto="gratuito")
        cupom.eventos.add(self.e)
        pedido = self.ate_pagamento(1, 0, codigo="CORTESIA")
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "confirmar"})
        self.assertEqual(self.ingressos(pedido)[0].situacao, "disponivel")
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn("Total do pedido: sem custo", mail.outbox[1].body)  # gratuito não vira pagamento recebido
        self.assertEqual(pedido.total if pedido.total else Decimal("0"), Decimal("0"))


class IngressoParaEntrada(Pago):
    def setUp(self):
        super().setUp()
        self.pedido = self.pagar()
        self.ings = self.ingressos(self.pedido)

    def test_tela_com_qr_situacao_e_1_de_3(self):
        r = self.client.get(reverse("pedidos:ingresso", args=[self.ings[0].codigo_curto]))
        self.assertContains(r, "Válido para a entrada")
        self.assertContains(r, "qr-ingresso")
        self.assertContains(r, "1 de 3")
        self.assertContains(r, self.ings[0].codigo_curto)
        self.assertContains(r, "Participante 1")
        self.assertContains(r, reverse("pedidos:ingresso", args=[self.ings[1].codigo_curto]))
        self.assertContains(r, "Baixe o PDF para abrir sem internet")
        meia = self.client.get(reverse("pedidos:ingresso", args=[self.ings[2].codigo_curto]))
        self.assertContains(meia, "3 de 3")
        self.assertContains(meia, "Leve o documento que comprova a meia-entrada.")

    def test_baixar_pdf(self):
        r = self.client.get(reverse("pedidos:ingresso_pdf", args=[self.ings[0].codigo_curto]))
        self.assertEqual(r["Content-Type"], "application/pdf")
        self.assertIn(f'filename="ingresso-{self.ings[0].codigo_curto}.pdf"', r["Content-Disposition"])
        self.assertTrue(r.content.startswith(b"%PDF"))

    def test_link_do_email_abre_sem_conta_so_aquele_ingresso(self):
        self.client.logout()
        corpo = next(m for m in mail.outbox if m.to == ["p2@exemplo.test"]).body
        link = re.search(r"http://localhost:8000(/ingresso/\S+)", corpo).group(1)
        r = self.client.get(link)
        self.assertContains(r, "Participante 2")
        self.assertNotContains(r, "de 3")
        chave = link.split("?a=")[1]
        pdf = self.client.get(reverse("pedidos:ingresso_pdf", args=[self.ings[1].codigo_curto]) + f"?a={chave}")
        self.assertEqual(pdf.status_code, 200)
        outro = self.client.get(reverse("pedidos:ingresso", args=[self.ings[0].codigo_curto]) + f"?a={chave}")
        self.assertEqual(outro.status_code, 302)
        self.assertIn(reverse("login"), outro.url)

    def test_outra_conta_nao_abre(self):
        self.client.force_login(self.comprador("outra@exemplo.test", cpf="11144477735"))
        self.assertEqual(self.client.get(reverse("pedidos:ingresso", args=[self.ings[0].codigo_curto])).status_code, 404)

    def test_cancelado_e_emitindo_sem_qr(self):
        Ingresso.objects.filter(pk=self.ings[0].pk).update(situacao="cancelado")
        r = self.client.get(reverse("pedidos:ingresso", args=[self.ings[0].codigo_curto]))
        self.assertContains(r, "Cancelado")
        self.assertNotContains(r, "qr-ingresso")
        Ingresso.objects.filter(pk=self.ings[1].pk).update(situacao="emitindo")
        r = self.client.get(reverse("pedidos:ingresso", args=[self.ings[1].codigo_curto]))
        self.assertContains(r, "você não precisa fazer nada")
        self.assertNotContains(r, "qr-ingresso")
        self.assertEqual(self.client.get(reverse("pedidos:ingresso_pdf", args=[self.ings[1].codigo_curto])).status_code, 404)

    def test_meus_ingressos_por_evento_e_sessao(self):
        """Carteira (revisão do usuário, 30/12/2026): abas Próximos, Histórico e Cancelados; um cartão por sessão,
        só o primeiro aberto; o pedido fica no menu ⋮, sem "Confirmado" repetido."""
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        html = tela.content.decode()
        self.assertContains(tela, 'aria-current="page">Próximos <span class="contagem">3</span>')
        self.assertContains(tela, '<details class="carteira-sessao"', count=1)
        self.assertContains(tela, f'id="s{self.sessao.pk}" open')
        self.assertContains(tela, "3 ingressos disponíveis")
        self.assertContains(tela, f"Ver pedido #{self.pedido.numero}", count=3)
        self.assertNotContains(tela, "Confirmado")
        self.assertLess(html.index("Festival Expressar 2026"), html.index("Abrir ingresso"))
        Sessao.objects.filter(pk=self.sessao.pk).update(inicio=timezone.now() - timedelta(days=1))
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, "Você não tem ingressos para as próximas sessões.")
        self.assertContains(tela, 'Histórico <span class="contagem">3</span>')
        tela = self.client.get(reverse("pedidos:meus_ingressos") + "?aba=historico")
        self.assertContains(tela, '<details class="carteira-sessao"', count=1)
        self.assertContains(tela, "3 ingressos<")
        self.assertNotContains(tela, "Cancelar ingresso")

    def test_meus_ingressos_e_compra_confirmada_com_os_botoes(self):
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, "Abrir ingresso", count=3)
        self.assertContains(tela, "Baixar PDF", count=3)
        self.assertContains(self.client.get(reverse("pedidos:pedido", args=[self.pedido.numero])), "Abrir ingresso", count=3)


class QrPrimeiro31(Pago):
    """Melhorias 5 e 6 da 3.1ª revisão (aprovadas): QR em primeiro lugar, ações secundárias juntas, movimento curto."""

    def setUp(self):
        super().setUp()
        self.pedido = self.pagar()
        self.ings = self.ingressos(self.pedido)

    def test_qr_antes_das_acoes_secundarias_agrupadas(self):
        html = self.client.get(reverse("pedidos:ingresso", args=[self.ings[0].codigo_curto])).content.decode()
        grupo = html.index('class="ingresso-acoes"')
        self.assertLess(html.index('class="qr-ingresso"'), grupo)
        trecho = html[grupo:html.index('<details class="ingresso-detalhes">')]
        for acao in ("Baixar PDF", "Adicionar à agenda"):
            self.assertIn(acao, trecho)
        self.assertNotIn("botao botao-largo", html)  # nenhuma ação compete com o QR

    def test_lista_com_abrir_ingresso_antes_da_agenda(self):
        html = self.client.get(reverse("pedidos:meus_ingressos")).content.decode()
        self.assertLess(html.index("Abrir ingresso"), html.index('class="carteira-ferramentas"'))

    def test_transicoes_entre_120_e_180_ms_e_movimento_reduzido(self):
        import re
        from pathlib import Path

        from django.conf import settings
        css = (Path(settings.BASE_DIR) / "static" / "app.css").read_text()
        self.assertIn(":root { --ms-duracao-rapida: 120ms; --ms-duracao-media: 180ms;", css)
        for regra in re.findall(r"(?:transition|animation):[^;}]*", css):
            for tempo in re.findall(r"(?<![\w.-])(\d*\.?\d+)(ms|s)\b", regra):
                ms = float(tempo[0]) * (1000 if tempo[1] == "s" else 1)
                # Fora: indicadores contínuos (girar, respirar) e o cronômetro da galeria, que não são transições.
                if "infinite" not in regra and "galeria-intervalo" not in regra:
                    self.assertLessEqual(ms, 180, regra)
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)
