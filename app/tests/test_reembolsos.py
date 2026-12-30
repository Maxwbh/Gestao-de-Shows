"""Cancelar e reembolsar: o comprador pede (HU-063) e a equipe decide no painel (HU-082)."""
from datetime import timedelta
from decimal import Decimal
from unittest import mock

from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from configuracoes.models import RegrasVenda
from contas.models import AcessoEspetaculo, MembroEquipe, Perfil, Usuario
from cupons.models import Cupom, UsoCupom
from eventos.models import Evento, JanelaVenda, Sessao
from financeiro import reembolsos as rb
from financeiro.models import Reembolso
from ingressos.models import EstoqueSessao
from kits.models import Kit
from pagamentos.cobranca_api import ApiSimulada
from pagamentos.models import Cobranca
from pagamentos.servicos import FalhaTemporaria, RecusaDaApi, processar_aviso
from pedidos.models import Ingresso, Pedido
from privacidade.models import RegistroAuditoria
from tests.test_compra import SENHA
from tests.test_emissao import Pago
from tests.test_kits_compra import ComKitAVenda


class ComPedidoPago(Pago):
    def setUp(self):
        super().setUp()
        self.pedido = self.pagar(2, 0)
        self.itens = list(self.pedido.itens.order_by("pk"))
        mail.outbox.clear()

    def cancelar(self, *itens, motivo="Não poderei ir", acao="confirmar"):
        return self.client.post(reverse("pedidos:cancelar", args=[self.pedido.numero]),
                                {"item": [i.pk for i in itens], "motivo": motivo, "acao": acao}, follow=True)

    def envelhecer(self, dias):
        Pedido.objects.filter(pk=self.pedido.pk).update(confirmado_em=timezone.now() - timedelta(days=dias))
        self.pedido.refresh_from_db()

    def equipe(self, perfil, email):
        u = Usuario.objects.create_user(email, SENHA, nome=f"Equipe {perfil}")
        MembroEquipe.objects.create(usuario=u, perfis=[perfil])
        return u


class CancelarNoArrependimento(ComPedidoPago):
    def test_meus_ingressos_mostra_cancelar_e_a_revisao_explica(self):
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, "Cancelar ingresso", count=2)
        r = self.client.get(reverse("pedidos:cancelar", args=[self.pedido.numero]) + f"?item={self.itens[0].pk}")
        self.assertContains(r, "Até 7 dias depois da compra e até 48 horas antes da sessão")
        self.assertContains(r, f'value="{self.itens[0].pk}" checked')
        r = self.cancelar(self.itens[0], acao="revisar")
        self.assertContains(r, "Cancelamento na hora")
        self.assertContains(r, "R$ 80,00")
        self.assertFalse(Reembolso.objects.exists())

    def test_cancelar_um_ingresso_devolve_o_pix_e_o_lugar(self):
        ocupados = self.ocupados()
        with self.captureOnCommitCallbacks(execute=True):
            r = self.cancelar(self.itens[0])
        self.assertContains(r, "Cancelamento feito.")
        reembolso = Reembolso.objects.get()
        self.assertEqual((reembolso.situacao, reembolso.origem, reembolso.valor, reembolso.total, reembolso.dentro_do_arrependimento),
                         ("concluido", "comprador", Decimal("80.00"), False, True))
        self.assertTrue(reembolso.id_externo.startswith(f"GS{self.pedido.numero}R"))
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.situacao, "parcial")
        self.assertEqual(Ingresso.objects.get(item=self.itens[0]).situacao, "cancelado")
        self.assertEqual(Ingresso.objects.get(item=self.itens[1]).situacao, "disponivel")
        self.assertEqual(self.ocupados(), ocupados - 1)
        self.assertEqual(EstoqueSessao.objects.get(tipo_ingresso=self.tipo, sessao=self.sessao).ocupados, 1)
        self.assertEqual([m.subject for m in mail.outbox], [f"Pedido #{self.pedido.numero}: reembolso de R$ 80,00"])
        self.assertIn("no Pix que pagou o pedido", mail.outbox[0].body)
        tela = self.client.get(reverse("pedidos:meus_ingressos"))
        self.assertContains(tela, "Cancelado · reembolsado")
        self.assertContains(tela, "Cancelar ingresso", count=1)
        # O cancelado vai para o fim, recolhido; a contagem fala dos que valem (teste como comprador, 30/12/2026).
        html = tela.content.decode()
        self.assertContains(tela, "1 ingresso · 1 cancelado")
        self.assertContains(tela, "Ingressos cancelados (1)")
        self.assertLess(html.index("Cancelar ingresso"), html.index("Ingressos cancelados (1)"))
        self.assertLess(html.index("Ingressos cancelados (1)"), html.index("Cancelado · reembolsado"))
        self.assertNotIn("· Confirmado", html)  # o selo Disponível já diz
        tela = self.client.get(reverse("pedidos:pedido", args=[self.pedido.numero]))
        self.assertContains(tela, "Parte dos ingressos deste pedido foi cancelada")
        acoes = set(RegistroAuditoria.objects.filter(objeto_tipo="reembolso").values_list("acao", flat=True))
        self.assertEqual(acoes, {"reembolso.solicitar", "reembolso.efetivar", "reembolso.pix"})

    def test_cancelar_tudo_reembolsa_o_pedido(self):
        with self.captureOnCommitCallbacks(execute=True):
            self.cancelar(*self.itens)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.situacao, "reembolsado")
        self.assertTrue(Reembolso.objects.get().total)

    def test_cartao_fica_fazer_no_banco(self):
        Cobranca.objects.filter(pedido=self.pedido).update(meio="cartao")
        r = self.cancelar(self.itens[0])
        self.assertContains(r, "O estorno de R$ 80,00 no cartão é feito pela produtora")
        self.assertEqual(Reembolso.objects.get().situacao, "fazer_no_banco")
        self.assertEqual(Ingresso.objects.get(item=self.itens[0]).situacao, "cancelado")

    def test_nao_cancela_ingresso_usado_nem_duas_vezes(self):
        Ingresso.objects.filter(item=self.itens[0]).update(situacao="usado")
        r = self.cancelar(self.itens[0])
        self.assertContains(r, "Ingresso já usado na portaria.")
        with self.captureOnCommitCallbacks(execute=True):
            self.cancelar(self.itens[1])
        r = self.cancelar(self.itens[1])
        self.assertContains(r, "Esse item não está mais neste pedido.")
        self.assertEqual(Reembolso.objects.count(), 1)

    def test_outro_comprador_nao_cancela(self):
        outra = self.comprador("joana@exemplo.test", cpf="11144477735")
        self.client.force_login(outra)
        self.assertEqual(self.client.get(reverse("pedidos:cancelar", args=[self.pedido.numero])).status_code, 404)


class CancelarForaDoPrazo(ComPedidoPago):
    def test_depois_de_7_dias_vai_para_analise(self):
        self.envelhecer(8)
        r = self.cancelar(self.itens[0], acao="revisar")
        self.assertContains(r, "Vai para análise")
        self.assertContains(r, "O prazo de arrependimento terminou em")
        with self.captureOnCommitCallbacks(execute=True):
            r = self.cancelar(self.itens[0])
        self.assertContains(r, "Pedido de cancelamento enviado para a análise da produtora")
        reembolso = Reembolso.objects.get()
        self.assertEqual((reembolso.situacao, reembolso.dentro_do_arrependimento), ("solicitado", False))
        self.assertEqual(Ingresso.objects.get(item=self.itens[0]).situacao, "disponivel")
        self.assertEqual(mail.outbox[0].subject, f"Pedido #{self.pedido.numero}: cancelamento em análise")
        self.assertContains(self.client.get(reverse("pedidos:meus_ingressos")), "Cancelamento em análise")

    def test_perto_da_sessao_vai_para_analise(self):
        Sessao.objects.filter(pk=self.sessao.pk).update(inicio=timezone.now() + timedelta(hours=30))
        # Regras novas não mudam o pedido já feito (B7): continua com 48 h da compra.
        RegrasVenda.objects.update_or_create(pk=1, defaults={"cancelamento_ate_horas_antes": 24})
        self.cancelar(self.itens[0])
        self.assertEqual(Reembolso.objects.get().situacao, "solicitado")
        Pedido.objects.filter(pk=self.pedido.pk).update(regras_compra={**self.pedido.regras_compra, "cancelamento_ate_horas_antes": 24})
        self.cancelar(self.itens[1])
        self.assertEqual(Reembolso.objects.order_by("-pk").first().situacao, "processando")

    def test_sessao_que_ja_passou_nao_cancela(self):
        Sessao.objects.filter(pk=self.sessao.pk).update(inicio=timezone.now() - timedelta(hours=1))
        r = self.client.get(reverse("pedidos:cancelar", args=[self.pedido.numero]))
        self.assertContains(r, "A sessão já aconteceu")
        self.assertContains(r, "Não há ingressos que possam ser cancelados")


class PainelDeReembolsos(ComPedidoPago):
    def setUp(self):
        super().setUp()
        self.envelhecer(10)
        self.cancelar(self.itens[0], motivo="Viagem")
        self.reembolso = Reembolso.objects.get()
        self.fin = self.equipe(Perfil.FINANCEIRO, "fin@exemplo.test")
        self.client.force_login(self.fin)
        mail.outbox.clear()

    def url(self, nome="reembolso", *args):
        return reverse(f"financeiro:{nome}", args=args or ([self.reembolso.pk] if nome == "reembolso" else []))

    def test_fila_mostra_pendentes_com_prazo_cdc(self):
        tela = self.client.get(self.url("reembolsos"))
        self.assertContains(tela, f"#{self.pedido.numero}")
        self.assertContains(tela, "Viagem")
        self.assertContains(tela, "Fora · comprou")
        self.assertContains(tela, "Pendentes (1)")
        self.assertContains(tela, "Aprovar")
        self.assertNotContains(self.client.get(self.url("reembolsos") + "?f=concluidos"), f"#{self.pedido.numero}")
        self.assertContains(self.client.get(self.url("reembolsos") + f"?f=todos&q={self.pedido.numero}"), "Viagem")

    def test_aprovar_pela_fila(self):
        with self.captureOnCommitCallbacks(execute=True):
            r = self.client.post(self.url(), {"acao": "aprovar", "voltar": "lista"}, follow=True)
        self.assertContains(r, "aprovado. Os ingressos foram cancelados")
        self.reembolso.refresh_from_db()
        self.assertEqual((self.reembolso.situacao, self.reembolso.decidido_por), ("concluido", self.fin))
        self.assertEqual(Ingresso.objects.get(item=self.itens[0]).situacao, "cancelado")
        self.assertEqual(len(mail.outbox), 1)

    def test_recusar_exige_motivo_e_avisa_o_comprador(self):
        r = self.client.post(self.url(), {"acao": "recusar", "motivo_recusa": " "}, follow=True)
        self.assertContains(r, "Escreva o motivo da recusa")
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(self.url(), {"acao": "recusar", "motivo_recusa": "Fora da política do evento"})
        self.reembolso.refresh_from_db()
        self.assertEqual((self.reembolso.situacao, self.reembolso.motivo_recusa), ("recusado", "Fora da política do evento"))
        self.assertEqual(Ingresso.objects.get(item=self.itens[0]).situacao, "disponivel")
        self.assertIn("Motivo: Fora da política do evento", mail.outbox[0].body)
        r = self.client.post(self.url(), {"acao": "aprovar"}, follow=True)
        self.assertContains(r, "Este reembolso mudou de situação")

    def test_cartao_conclui_com_comprovante(self):
        Cobranca.objects.filter(pedido=self.pedido).update(meio="cartao", parcelas=3)
        self.client.post(self.url(), {"acao": "aprovar"})
        self.reembolso.refresh_from_db()
        self.assertEqual(self.reembolso.situacao, "fazer_no_banco")
        self.assertContains(self.client.get(self.url("reembolsos") + "?f=banco"), "Cartão 3x")
        r = self.client.post(self.url(), {"acao": "concluir"}, follow=True)
        self.assertContains(r, "Anexe o comprovante")
        arquivo = SimpleUploadedFile("estorno.pdf", b"%PDF-1.4 estorno", content_type="application/pdf")
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(self.url(), {"acao": "concluir", "comprovante": arquivo})
        self.reembolso.refresh_from_db()
        self.assertEqual(self.reembolso.situacao, "concluido")
        self.assertTrue(self.reembolso.comprovante.name.endswith("estorno.pdf"))
        self.assertIn("no cartão usado na compra", mail.outbox[0].body)
        baixar = self.client.get(self.url("comprovante", self.reembolso.pk))
        self.assertEqual(b"".join(baixar.streaming_content), b"%PDF-1.4 estorno")
        self.reembolso.comprovante.delete(save=False)

    def test_contagens_no_mesmo_recorte_da_lista(self):
        """Plano de UX, E1: as abas contam só o que a pessoa vê e o filtro escolhido."""
        outro = Evento.objects.get(pk=self.e.pk)
        outro.pk = outro.id = None
        outro.nome, outro.slug = "Outro evento", "outro-evento"
        outro.save()
        self.assertContains(self.client.get(self.url("reembolsos")), "Pendentes (1)")
        self.assertContains(self.client.get(self.url("reembolsos") + f"?evento={outro.pk}"), "Pendentes (0)")
        self.assertContains(self.client.get(self.url("reembolsos") + "?q=ninguem-com-esse-nome"), "Pendentes (0)")
        # Produtor tem abrangência Sistema (A1): um vínculo antigo com outro evento não esconde nada.
        antigo = self.equipe(Perfil.PRODUTOR, "antigo@exemplo.test")
        AcessoEspetaculo.objects.create(membro=antigo.membro_equipe, evento=outro, perfil=Perfil.PORTARIA)
        self.client.force_login(antigo)
        tela = self.client.get(self.url("reembolsos"))
        self.assertContains(tela, "Pendentes (1)")
        self.assertContains(tela, f"#{self.pedido.numero}")

    def test_produtor_ve_mas_nao_decide_e_portaria_nao_entra(self):
        self.client.force_login(self.equipe(Perfil.PRODUTOR, "prod@exemplo.test"))
        tela = self.client.get(self.url("reembolsos"))
        self.assertContains(tela, "Seu perfil vê os reembolsos")
        self.assertNotContains(tela, "Reembolso manual")
        self.assertEqual(self.client.post(self.url(), {"acao": "aprovar"}).status_code, 403)
        self.assertEqual(self.client.get(self.url("reembolso_novo")).status_code, 403)
        self.client.force_login(self.equipe(Perfil.PORTARIA, "port@exemplo.test"))
        self.assertEqual(self.client.get(self.url("reembolsos")).status_code, 403)
        self.client.force_login(self.u)
        self.assertEqual(self.client.get(self.url("reembolsos")).status_code, 403)


class DevolucaoDoPix(ComPedidoPago):
    def test_falha_temporaria_fica_em_processamento_e_o_worker_conclui(self):
        api = ApiSimulada()
        with mock.patch.object(api, "devolver_pix", side_effect=FalhaTemporaria("timeout")):
            with self.captureOnCommitCallbacks(execute=True):
                rb.solicitar(self.pedido, [self.itens[0].pk], self.u, "", timezone.now(), api)
        r = Reembolso.objects.get()
        self.assertEqual((r.situacao, r.tentativas, r.erro), ("processando", 1, "timeout"))
        id_devolucao = r.id_externo
        # A resposta se perdeu mas o banco devolveu: a próxima volta consulta pelo mesmo id.
        api.devolucoes[id_devolucao] = ("tx", r.valor)
        Reembolso.objects.filter(pk=r.pk).update(atualizado_em=timezone.now() - timedelta(minutes=5))
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(rb.retomar_pix(api), 1)
        r.refresh_from_db()
        self.assertEqual((r.situacao, r.id_externo, r.tentativas), ("concluido", id_devolucao, 1))

    def test_recusa_falha_e_tentar_de_novo_usa_id_novo(self):
        api = ApiSimulada()
        with mock.patch.object(api, "devolver_pix", side_effect=RecusaDaApi("saldo insuficiente")):
            with self.captureOnCommitCallbacks(execute=True):
                rb.solicitar(self.pedido, [self.itens[0].pk], self.u, "", timezone.now(), api)
        r = Reembolso.objects.get()
        self.assertEqual(r.situacao, "falhou")
        self.assertIn("saldo insuficiente", r.erro)
        primeiro = r.id_externo
        with self.captureOnCommitCallbacks(execute=True):
            rb.tentar_de_novo(r, self.adm, timezone.now(), api)
        r.refresh_from_db()
        self.assertEqual((r.situacao, r.tentativas), ("concluido", 2))
        self.assertNotEqual(r.id_externo, primeiro)

    def test_banco_nao_realizou(self):
        api = ApiSimulada()
        with mock.patch.object(api, "devolver_pix", return_value={"status": "NAO_REALIZADO"}):
            with self.captureOnCommitCallbacks(execute=True):
                rb.solicitar(self.pedido, [self.itens[0].pk], self.u, "", timezone.now(), api)
        self.assertEqual(Reembolso.objects.get().erro, "O banco não realizou a devolução do Pix.")


class ReembolsoManual(ComPedidoPago):
    def test_manual_exige_motivo_e_sai_aprovado(self):
        self.client.force_login(self.adm)
        url = reverse("financeiro:reembolso_novo")
        tela = self.client.get(url + f"?pedido={self.pedido.numero}")
        self.assertContains(tela, "Participante 1")
        r = self.client.post(url, {"pedido": self.pedido.numero, "item": [self.itens[1].pk], "motivo": ""})
        self.assertContains(r, "Informe o motivo do reembolso")
        with self.captureOnCommitCallbacks(execute=True):
            r = self.client.post(url, {"pedido": self.pedido.numero, "item": [self.itens[1].pk], "motivo": "Pedido duplicado"},
                                 follow=True)
        self.assertContains(r, "Reembolso manual do pedido")
        reembolso = Reembolso.objects.get()
        self.assertEqual((reembolso.origem, reembolso.situacao, reembolso.solicitado_por), ("manual", "concluido", self.adm))
        self.assertContains(self.client.get(url + "?pedido=999999"), "Pedido #999999 não encontrado")


class CupomDevolvido(ComPedidoPago):
    def test_uso_volta_so_com_a_venda_aberta(self):
        cupom = Cupom.objects.create(codigo="VOLTA10", origem="promocional", tipo_desconto="percentual",
                                     valor_desconto=Decimal("10"), limite_usos=5, usos_feitos=2)
        for item in self.itens:
            UsoCupom.objects.create(cupom=cupom, pedido=self.pedido, item=item, usuario=self.u, situacao="confirmado",
                                    valor_desconto=Decimal("0"))
        with self.captureOnCommitCallbacks(execute=True):
            self.cancelar(self.itens[0])
        cupom.refresh_from_db()
        self.assertEqual(cupom.usos_feitos, 1)
        self.assertTrue(Reembolso.objects.get().itens.get().uso_cupom_devolvido)
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS).update(estado_manual=JanelaVenda.Manual.FECHADA)
        with self.captureOnCommitCallbacks(execute=True):
            self.cancelar(self.itens[1])
        cupom.refresh_from_db()
        self.assertEqual(cupom.usos_feitos, 1)
        self.assertFalse(Reembolso.objects.order_by("-pk").first().itens.get().uso_cupom_devolvido)


class CancelarKit(ComKitAVenda):
    def pagar_kit(self):
        pedido = self.reservar(1)
        self.client.post(reverse("pedidos:kit_pedido", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-k", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        pedido.refresh_from_db()
        mail.outbox.clear()
        return pedido

    def test_kit_sem_uso_cancela_inteiro_e_os_cupons_param(self):
        pedido = self.pagar_kit()
        self.assertContains(self.client.get(reverse("pedidos:meus_kits")), "Cancelar o kit")
        with self.captureOnCommitCallbacks(execute=True):
            r = self.client.post(reverse("pedidos:cancelar", args=[pedido.numero]), {"acao": "confirmar"}, follow=True)
        self.assertContains(r, "Cancelamento feito.")
        pedido.refresh_from_db()
        self.assertEqual(pedido.situacao, "reembolsado")
        self.assertEqual(set(Cupom.objects.filter(kit_vendido__pedido=pedido).values_list("situacao", flat=True)), {"cancelado"})
        self.assertEqual(Kit.objects.get(pk=self.kit.pk).ocupados, 0)

    def test_kit_com_uso_nao_cancela(self):
        pedido = self.pagar_kit()
        cupom = Cupom.objects.filter(kit_vendido__pedido=pedido).first()
        UsoCupom.objects.create(cupom=cupom, pedido=pedido, usuario=self.maria, situacao="confirmado", valor_desconto=Decimal("80"))
        self.assertNotContains(self.client.get(reverse("pedidos:meus_kits")), "Cancelar o kit")
        r = self.client.post(reverse("pedidos:cancelar", args=[pedido.numero]), {"acao": "confirmar"}, follow=True)
        self.assertContains(r, "Algum cupom do kit já foi usado.")
        self.assertFalse(Reembolso.objects.exists())
