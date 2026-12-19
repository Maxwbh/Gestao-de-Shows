"""Modelos de e-mail (HU-173), log de envios e e-mails automáticos do evento (HU-091)."""
from datetime import timedelta
from unittest import mock

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from comunicacao import agendadas
from comunicacao import modelos as md
from comunicacao.models import ComunicacaoAgendada, EnvioEmail, ModeloEmail
from contas.models import Perfil
from eventos.models import Sessao
from pedidos.models import Ingresso
from privacidade.models import RegistroAuditoria
from tests.test_emissao import Pago
from tests.test_eventos import membro

C = ModeloEmail.Codigo


class ComAdm(Pago):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.adm)

    def pagar(self, inteiras=2, meias=1):
        """Compra como Maria e volta para a equipe."""
        pedido = super().pagar(inteiras, meias)
        self.client.force_login(self.adm)
        return pedido


class Modelos(ComAdm):

    def modelo(self, codigo):
        md.garantir_todos()
        return ModeloEmail.objects.get(codigo=codigo)

    def test_lista_tem_todos_os_modelos_do_sistema(self):
        r = self.client.get(reverse("cadastros:emails"))
        self.assertContains(r, "Modelos de e-mail")
        for nome in ("Confirmação do pedido com ingresso", "Evento adiado", "Cupons do kit", "Cortesia", "Convite da equipe",
                     "Lembrete antes do evento", "Reembolso concluído"):
            self.assertContains(r, nome)
        self.assertEqual(ModeloEmail.objects.filter(sistema=True).count(), len(md._padroes()))
        self.client.force_login(membro("paulo@expressar.test", Perfil.PRODUTOR))
        self.assertEqual(self.client.get(reverse("cadastros:emails")).status_code, 200)
        self.client.force_login(membro("eva@expressar.test", Perfil.PORTARIA))
        self.assertEqual(self.client.get(reverse("cadastros:emails")).status_code, 403)

    def test_variavel_desconhecida_previa_e_teste(self):
        m = self.modelo(C.CONFIRMACAO_PEDIDO)
        url = reverse("cadastros:email", args=[m.pk])
        r = self.client.post(url, {"acao": "salvar", "assunto": "Oi {nome}", "corpo": "Seu {ingresso} e {link_ingresso}"})
        self.assertContains(r, "Variáveis desconhecidas para este e-mail: {ingresso}")
        self.assertContains(r, "{link_ingresso}")  # lista de apoio
        corpo = "Olá, {nome}! Seu ingresso para {evento}: {link_ingresso}"
        r = self.client.post(url, {"acao": "previa", "assunto": "Ingresso de {evento}", "corpo": corpo})
        self.assertContains(r, "Prévia com dados de exemplo")
        self.assertContains(r, "Ingresso de Festival Expressar 2026")
        mail.outbox.clear()
        envios = EnvioEmail.objects.count()
        r = self.client.post(url, {"acao": "teste", "assunto": "Ingresso de {evento}", "corpo": corpo}, follow=True)
        self.assertContains(r, f"E-mail de teste enviado para {self.adm.email}")
        self.assertEqual(mail.outbox[0].to, [self.adm.email])
        self.assertEqual(mail.outbox[0].subject, "[Teste] Ingresso de Festival Expressar 2026")
        self.assertEqual(EnvioEmail.objects.count(), envios)  # o teste não entra no log
        m.refresh_from_db()
        self.assertNotIn("Olá, {nome}!", m.corpo)  # e não salva

    def test_salvar_vale_no_proximo_envio_e_restaurar(self):
        m = self.modelo(C.CONFIRMACAO_PEDIDO)
        url = reverse("cadastros:email", args=[m.pk])
        self.client.post(url, {"acao": "salvar", "assunto": "Expressar: {evento}", "corpo": "Oi, {nome}! {link_ingresso}"})
        self.assertTrue(RegistroAuditoria.objects.filter(acao="email.modelo_salvar").exists())
        mail.outbox.clear()
        self.pagar(1, 0)
        self.assertEqual(mail.outbox[0].subject, "Expressar: Festival Expressar 2026")
        self.assertTrue(mail.outbox[0].body.startswith("Oi, Participante 1!"))
        self.assertContains(self.client.get(reverse("cadastros:emails")), "Editado")
        self.client.post(url, {"acao": "restaurar"})
        m.refresh_from_db()
        self.assertEqual(m.assunto, "Seu ingresso: {evento} · {sessao}")
        r = self.client.post(url, {"acao": "excluir"}, follow=True)
        self.assertContains(r, "Modelos do sistema podem ser editados, mas não excluídos.")

    def test_personalizado_criar_e_excluir(self):
        r = self.client.post(reverse("cadastros:emails"), {"acao": "novo"})
        m = ModeloEmail.objects.get(codigo=C.PERSONALIZADO)
        self.assertRedirects(r, reverse("cadastros:email", args=[m.pk]))
        self.client.post(reverse("cadastros:email", args=[m.pk]), {"acao": "salvar", "nome": "Agradecimento", "ativo": "1",
                                                                  "assunto": "Obrigado, {nome}", "corpo": "Até o próximo {evento}!"})
        m.refresh_from_db()
        self.assertEqual(m.nome, "Agradecimento")
        c = ComunicacaoAgendada.objects.create(evento=self.e, modelo=m, gatilho="apos_evento", deslocamento=12)
        r = self.client.post(reverse("cadastros:email", args=[m.pk]), {"acao": "excluir"}, follow=True)
        self.assertContains(r, "está em uma comunicação agendada")
        c.delete()
        self.client.post(reverse("cadastros:email", args=[m.pk]), {"acao": "excluir"})
        self.assertFalse(ModeloEmail.objects.filter(pk=m.pk).exists())

    def test_convite_da_equipe_usa_o_modelo_e_vai_para_o_log(self):
        m = self.modelo(C.CONVITE_EQUIPE)
        md.salvar(m, m.nome, "Bem-vinda à Expressar", "Oi, {nome}! {quem} chamou você. Aceite: {link}", self.adm)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("configuracoes:equipe_convidar"),
                             {"nome": "Eva Martins", "email": "eva@expressar.test", "perfil": "portaria", "eventos": [self.e.pk]})
        self.assertEqual(mail.outbox[0].subject, "Bem-vinda à Expressar")
        self.assertIn("Oi, Eva Martins!", mail.outbox[0].body)
        self.assertIn("/convite/", mail.outbox[0].body)
        envio = EnvioEmail.objects.get(modelo=m)
        self.assertEqual((envio.destinatario_email, envio.situacao), ("eva@expressar.test", "enviado"))


class Automaticos(ComAdm):
    def setUp(self):
        super().setUp()
        self.url = reverse("eventos:comunicacoes", args=[self.e.pk])
        md.garantir_todos()
        self.lembrete = ModeloEmail.objects.get(codigo=C.LEMBRETE_EVENTO)

    def criar(self, gatilho, n):
        return self.client.post(self.url, {"acao": "criar", "modelo": self.lembrete.pk, "gatilho": gatilho, "deslocamento": n},
                                follow=True)

    def test_dias_antes_manda_um_por_ingresso_uma_vez_e_de_novo_se_adiar(self):
        pedido = self.pagar(2, 0)
        r = self.criar("dias_antes", "3")
        self.assertContains(r, "Comunicação criada: Lembrete antes do evento, 3 dias antes da sessão.")
        mail.outbox.clear()
        self.assertEqual(agendadas.varrer(), 0)  # a sessão é daqui a 60 dias
        quase = self.sessao.inicio - timedelta(days=2)
        self.assertEqual(agendadas.varrer(quase), 2)
        self.assertEqual(sorted(m.to[0] for m in mail.outbox), ["p1@exemplo.test", "p2@exemplo.test"])
        self.assertIn("Lembrete: Festival Expressar 2026 em", mail.outbox[0].subject)
        self.assertIn("/ingresso/", mail.outbox[0].body)
        self.assertEqual(agendadas.varrer(quase), 0)
        self.assertEqual(EnvioEmail.objects.filter(pedido=pedido, modelo=self.lembrete, situacao="enviado").count(), 2)
        # Adiado: a nova data ganha o lembrete de novo.
        Sessao.objects.filter(pk=self.sessao.pk).update(inicio=self.sessao.inicio + timedelta(days=7))
        self.assertEqual(agendadas.varrer(quase + timedelta(days=7)), 2)
        tela = self.client.get(self.url)
        self.assertContains(tela, "3 dias antes da sessão")
        self.assertContains(tela, '<td class="numero">4</td>', html=True)

    def test_apos_compra_so_para_quem_comprou_depois(self):
        self.pagar(1, 0)
        self.criar("apos_compra", "0")
        self.assertEqual(agendadas.varrer(), 0)
        # Um ingresso emitido depois de a comunicação existir recebe.
        Ingresso.objects.filter(pk=Ingresso.objects.order_by("-pk").first().pk).update(emitido_em=timezone.now() + timedelta(seconds=1))
        self.assertEqual(agendadas.varrer(timezone.now() + timedelta(seconds=2)), 1)

    def test_falha_tenta_de_novo_pausar_e_validacao(self):
        self.pagar(1, 0)
        self.criar("horas_antes", "48")
        quase = self.sessao.inicio - timedelta(hours=1)
        with mock.patch("comunicacao.agendadas.EmailMessage.send", side_effect=OSError("smtp fora")):
            self.assertEqual(agendadas.varrer(quase), 0)
        envio = EnvioEmail.objects.get(modelo=self.lembrete)
        self.assertEqual((envio.situacao, envio.tentativas), ("falhou", 1))
        self.assertEqual(agendadas.varrer(quase), 1)
        envio.refresh_from_db()
        self.assertEqual((envio.situacao, envio.tentativas), ("enviado", 2))
        c = ComunicacaoAgendada.objects.get(evento=self.e)
        r = self.client.post(self.url, {"acao": "excluir", "comunicacao": c.pk}, follow=True)
        self.assertContains(r, "Pause em vez de excluir.")
        self.client.post(self.url, {"acao": "alternar", "comunicacao": c.pk})
        c.refresh_from_db()
        self.assertFalse(c.ativa)
        r = self.criar("horas_antes", "0")
        self.assertContains(r, "Antes da sessão: ao menos 1.")
        # O log mostra o envio, filtrado pelo evento.
        log = self.client.get(reverse("cadastros:envios"), {"evento": self.e.pk, "situacao": "enviado"})
        self.assertContains(log, "p1@exemplo.test")
        self.assertContains(log, "2 tentativas")

    def test_evento_cancelado_nao_manda(self):
        self.pagar(1, 0)
        self.criar("dias_antes", "3")
        type(self.e).objects.filter(pk=self.e.pk).update(status="cancelado")
        self.assertEqual(agendadas.varrer(self.sessao.inicio - timedelta(days=1)), 0)
