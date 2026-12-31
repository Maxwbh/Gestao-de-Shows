"""Status do evento (HU-011), adiar (HU-017) e cancelar (HU-018)."""
from datetime import UTC, timedelta
from decimal import Decimal

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from comum import datas
from contas.models import MembroEquipe, Perfil, Usuario
from cupons.models import Cupom, UsoCupom
from eventos import situacao as st
from eventos.models import Adiamento, Evento, HistoricoStatusEvento, Sessao
from financeiro.models import Reembolso
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos.models import Ingresso, Pedido
from privacidade.models import RegistroAuditoria
from tests.test_compra import SENHA
from tests.test_emissao import Pago
from tests.test_kits_compra import ComKitAVenda


class ComPedido(Pago):
    def setUp(self):
        super().setUp()
        self.pedido = self.pagar(2, 0)
        mail.outbox.clear()

    def como_adm(self):
        self.client.force_login(self.adm)

    def nova(self, dias=90):
        return datas.exibir(self.sessao.inicio + timedelta(days=dias - 60), self.e.fuso_horario)


class Status(ComPedido):
    def test_encerrar_e_reabrir_vendas_vao_para_o_historico(self):
        self.como_adm()
        r = self.client.post(reverse("eventos:situacao", args=[self.e.pk]), {"acao": "mudar-vendas_encerradas"}, follow=True)
        self.assertContains(r, "Status mudou para Vendas encerradas.")
        self.e.refresh_from_db()
        self.assertEqual(self.e.status, "vendas_encerradas")
        self.client.post(reverse("eventos:situacao", args=[self.e.pk]), {"acao": "mudar-publicado"})
        self.e.refresh_from_db()
        self.assertEqual(self.e.status, "publicado")
        h = list(HistoricoStatusEvento.objects.filter(evento=self.e).order_by("pk").values_list("de", "para", "usuario"))
        self.assertEqual(h[-2:], [("publicado", "vendas_encerradas", self.adm.pk), ("vendas_encerradas", "publicado", self.adm.pk)])
        self.assertEqual(RegistroAuditoria.objects.filter(acao="evento.status").count(), 2)
        tela = self.client.get(reverse("eventos:situacao", args=[self.e.pk]))
        self.assertContains(tela, "Histórico de status")
        self.assertContains(tela, "Reabrir vendas" if self.e.status != "publicado" else "Encerrar vendas")

    def test_transicao_invalida_e_realizado_com_sessao_futura(self):
        with self.assertRaisesMessage(st.MudancaRecusada, "Ainda há sessão em"):
            st.mudar(self.e, "realizado", self.adm, timezone.now())
        Evento.objects.filter(pk=self.e.pk).update(status="realizado")
        with self.assertRaisesMessage(st.MudancaRecusada, "não pode passar para rascunho"):
            st.mudar(self.e, "rascunho", self.adm, timezone.now())

    def test_realizado_pede_confirmacao_e_o_beat_marca_os_passados(self):
        self.como_adm()
        r = self.client.post(reverse("eventos:situacao", args=[self.e.pk]), {"acao": "mudar-realizado"})
        self.assertContains(r, "Marcar como realizado?")
        self.assertEqual(st.realizar_passados(timezone.now()), 0)
        self.assertEqual(st.realizar_passados(self.sessao.inicio + timedelta(hours=13)), 1)
        self.e.refresh_from_db()
        self.assertEqual(self.e.status, "realizado")
        self.assertIsNone(HistoricoStatusEvento.objects.filter(evento=self.e).last().usuario)

    def test_pagina_publica_mostra_vendas_encerradas_sem_compra(self):
        st.mudar(self.e, "vendas_encerradas", self.adm, timezone.now())
        r = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        self.assertContains(r, "As vendas deste evento estão encerradas.")
        self.assertNotContains(r, "Ingressos à venda")


class Adiar(ComPedido):
    def adiar(self, confirmar=True, **extra):
        dados = {f"nova-{self.sessao.pk}": self.nova(), "motivo": "Reforma do auditório", "prazo": "30", "estender": "1",
                 "revisar": "1", **extra}
        if confirmar:
            dados["confirmar"] = "1"
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(reverse("eventos:adiar", args=[self.e.pk]), dados, follow=True)

    def test_revisar_mostra_quem_sera_avisado_e_nao_grava(self):
        self.como_adm()
        r = self.adiar(confirmar=False)
        self.assertContains(r, "2 participantes</strong> em 1 pedido")
        self.assertContains(r, "Adiar e avisar")
        self.assertFalse(Adiamento.objects.exists())

    def test_adiar_muda_a_data_estende_cupom_e_avisa(self):
        cupom = Cupom.objects.create(codigo="ANTES", origem="promocional", tipo_desconto="percentual", valor_desconto=10,
                                     valido_ate=timezone.now() + timedelta(days=50))
        cupom.eventos.add(self.e)
        antes = self.sessao.inicio
        self.como_adm()
        r = self.adiar()
        self.assertContains(r, "Evento adiado.")
        self.sessao.refresh_from_db()
        self.assertEqual(self.sessao.inicio - antes, timedelta(days=30))
        cupom.refresh_from_db()
        self.assertGreater(cupom.valido_ate, timezone.now() + timedelta(days=79))
        ad = Adiamento.objects.get()
        self.assertEqual(ad.sessoes.get().inicio_anterior, antes)
        self.assertEqual(set(Ingresso.objects.values_list("situacao", flat=True)), {"disponivel"})
        assuntos = {m.subject for m in mail.outbox}
        self.assertEqual(assuntos, {"Festival Expressar 2026 foi adiado: nova data"})
        self.assertEqual(len(mail.outbox), len(st.destinatarios(self.e)))
        self.assertIn("Reforma do auditório", mail.outbox[0].body)
        self.assertIn(ad.prazo_reembolso_ate.strftime("%d/%m/%Y"), mail.outbox[0].body)
        # HU-045: o .ics com o mesmo identificador e a nova data troca o compromisso na agenda.
        nome, ics, tipo = mail.outbox[0].attachments[0]
        self.assertEqual((nome, tipo.split(";")[0]), ("agenda.ics", "text/calendar"))
        self.assertIn(f"UID:sessao-{self.sessao.pk}@", ics)
        self.assertIn("METHOD:PUBLISH", ics)
        self.assertIn(f"DTSTART:{self.sessao.inicio.astimezone(UTC).strftime('%Y%m%dT%H%M%SZ')}", ics)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="evento.adiar").exists())

    def test_segunda_confirmacao_do_mesmo_adiamento_nao_repete_efeitos(self):
        """Plano de UX, C6: duas confirmações validadas antes de gravar geram um só adiamento."""
        cupom = Cupom.objects.create(codigo="ANTES2", origem="promocional", tipo_desconto="percentual", valor_desconto=10,
                                     valido_ate=timezone.now() + timedelta(days=50))
        cupom.eventos.add(self.e)
        agora = timezone.now()
        sessoes = st.sessoes_adiaveis(self.e, agora)
        leitura = st.ler_adiamento({f"nova-{self.sessao.pk}": self.nova(), "motivo": "Reforma do auditório", "prazo": "30",
                                    "estender": "1"}, sessoes)
        primeira, _ = st.validar_adiamento(self.e, sessoes, leitura, agora)
        segunda, _ = st.validar_adiamento(self.e, st.sessoes_adiaveis(self.e, agora), leitura, agora)
        st.adiar(self.e, primeira, self.adm, agora)
        cupom.refresh_from_db()
        validade = cupom.valido_ate
        with self.assertRaisesMessage(st.MudancaRecusada, "Este adiamento já foi registrado"):
            st.adiar(self.e, segunda, self.adm, agora)
        self.assertEqual(Adiamento.objects.count(), 1)
        cupom.refresh_from_db()
        self.assertEqual(cupom.valido_ate, validade)

    def test_validacoes(self):
        self.como_adm()
        r = self.adiar(confirmar=False, **{f"nova-{self.sessao.pk}": datas.exibir(self.sessao.inicio, self.e.fuso_horario),
                                           "motivo": ""})
        self.assertContains(r, "Mude a data ou a hora de pelo menos uma sessão.")
        self.assertContains(r, "Informe o motivo.")
        r = self.adiar(confirmar=False, **{f"nova-{self.sessao.pk}": "01/01/2020 10:00"})
        self.assertContains(r, "A nova data precisa ser no futuro.")

    def test_no_prazo_do_adiamento_o_reembolso_e_na_hora_mesmo_fora_do_cdc(self):
        self.como_adm()
        self.adiar()
        Pedido.objects.filter(pk=self.pedido.pk).update(confirmado_em=timezone.now() - timedelta(days=20))
        self.client.force_login(self.pedido.comprador)
        item = self.pedido.itens.first()
        with self.captureOnCommitCallbacks(execute=True):
            r = self.client.post(reverse("pedidos:cancelar", args=[self.pedido.numero]),
                                 {"item": [item.pk], "acao": "confirmar"}, follow=True)
        self.assertContains(r, "Cancelamento feito.")
        self.assertEqual(Reembolso.objects.get().origem, "adiamento")


class Cancelar(ComPedido):
    def cancelar(self, nome="Festival Expressar 2026"):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(reverse("eventos:cancelar", args=[self.e.pk]), {"nome": nome, "motivo": "Chuva forte"},
                                    follow=True)

    def test_previa_e_nome_errado(self):
        self.como_adm()
        r = self.client.get(reverse("eventos:cancelar", args=[self.e.pk]))
        self.assertContains(r, "1 pedido pago</strong> é reembolsado")
        self.assertContains(r, "Para confirmar, digite o nome do evento")
        r = self.cancelar("Festival")
        self.assertContains(r, "Digite o nome do evento exatamente")
        self.e.refresh_from_db()
        self.assertEqual(self.e.status, "publicado")

    def test_cancelar_reembolsa_pix_avisa_e_fecha_as_vendas(self):
        aberto_comprador = self.comprador("outro.comprador@exemplo.test", cpf="11144477735")
        self.client.force_login(aberto_comprador)
        self.adicionar(1, 0)
        self.carrinho(acao="continuar")
        aberto = Pedido.objects.get(comprador=aberto_comprador)
        self.assertEqual(aberto.situacao, "reservado")
        self.como_adm()
        r = self.cancelar()
        self.assertContains(r, "Evento cancelado.")
        self.assertContains(r, "Reembolsos do cancelamento")
        aviso = next(m for m in mail.outbox if m.subject.endswith("foi cancelado"))
        ics = aviso.attachments[0][1]  # HU-045: o convite cancelado apaga o compromisso da agenda
        self.assertIn("METHOD:CANCEL", ics)
        self.assertIn(f"UID:sessao-{self.sessao.pk}@", ics)
        self.assertIn("STATUS:CANCELLED", ics)
        self.e.refresh_from_db()
        self.assertEqual((self.e.status, self.e.motivo_cancelamento, self.e.cancelado_por), ("cancelado", "Chuva forte", self.adm))
        aberto.refresh_from_db()
        self.assertEqual(aberto.situacao, "cancelado")
        reembolso = Reembolso.objects.get(pedido=self.pedido)
        self.assertEqual((reembolso.origem, reembolso.situacao, reembolso.valor), ("cancelamento", "concluido", Decimal("160.00")))
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.situacao, "reembolsado")
        self.assertIn("Festival Expressar 2026 foi cancelado", {m.subject for m in mail.outbox})
        self.assertEqual(st.acompanhamento(self.e)["concluidos"], 1)
        pagina = self.client.get(reverse("pagina_evento", args=[self.e.slug]))
        self.assertContains(pagina, "Este evento foi cancelado.")
        self.assertEqual(self.client.post(reverse("pedidos:adicionar", args=[self.e.slug]), {}).status_code, 404)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="evento.cancelar").exists())

    def test_cartao_vai_para_a_fila_e_portaria_nao_cancela(self):
        Cobranca.objects.filter(pedido=self.pedido).update(meio="cartao")
        portaria = Usuario.objects.create_user("porta@expressar.test", SENHA, nome="Porta")
        MembroEquipe.objects.create(usuario=portaria, perfis=[Perfil.PORTARIA])
        self.client.force_login(portaria)
        self.assertEqual(self.client.get(reverse("eventos:cancelar", args=[self.e.pk])).status_code, 403)
        self.como_adm()
        self.cancelar()
        self.assertEqual(Reembolso.objects.get().situacao, "fazer_no_banco")
        self.assertEqual(st.acompanhamento(self.e)["banco"], 1)

    def test_nao_cancela_evento_realizado(self):
        Evento.objects.filter(pk=self.e.pk).update(status="realizado")
        self.como_adm()
        r = self.client.get(reverse("eventos:cancelar", args=[self.e.pk]), follow=True)
        self.assertContains(r, "não pode ser cancelado")


class CancelarComKit(ComKitAVenda):
    def pagar_kit(self, chave="ev-k"):
        pedido = self.reservar(1)
        self.client.post(reverse("pedidos:kit_pedido", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso(chave, cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        pedido.refresh_from_db()
        return pedido

    def test_kit_sem_uso_reembolsa_e_com_uso_nao(self):
        sem_uso, com_uso = self.pagar_kit(), self.pagar_kit("ev-k2")
        self.assertNotEqual(sem_uso, com_uso)
        cupom = Cupom.objects.filter(kit_vendido__pedido=com_uso).first()
        self.assertIsNotNone(cupom, (com_uso.situacao, sem_uso.situacao))
        UsoCupom.objects.create(cupom=cupom, pedido=com_uso, usuario=self.maria, situacao="confirmado", valor_desconto=Decimal("80"))
        previa = st.previa_cancelamento(self.e)
        self.assertEqual((previa.kits_sem_uso, previa.kits_com_uso), (1, 1))
        with self.captureOnCommitCallbacks(execute=True):
            st.cancelar(self.e, self.e.nome, "", self.adm, timezone.now())
        self.assertEqual(Reembolso.objects.get().pedido, sem_uso)
        self.assertEqual(set(Cupom.objects.filter(eventos=self.e).values_list("situacao", flat=True)), {"cancelado"})
        self.assertFalse(Sessao.objects.filter(evento_local__evento=self.e, ativa=False).exists())
