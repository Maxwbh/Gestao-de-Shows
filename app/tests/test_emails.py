"""Modelos de e-mail (HU-173), log de envios e e-mails automáticos do evento (HU-091)."""
from datetime import timedelta
from unittest import mock

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from comum import datas
from comunicacao import agendadas, lembretes
from comunicacao import modelos as md
from comunicacao.models import ComunicacaoAgendada, EnvioEmail, ModeloEmail
from contas.models import Perfil
from eventos.models import JanelaVenda, Sessao
from pagamentos.models import Cobranca
from pagamentos.servicos import expirar_pedido, processar_aviso
from pedidos.models import Ingresso, Pedido
from privacidade.models import RegistroAuditoria
from tests.test_emissao import Pago
from tests.test_eventos import membro
from tests.test_kits_compra import ComKitAVenda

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

    def test_buscar_modelo_por_nome_ou_assunto(self):
        modelo = md.criar_personalizado(self.adm)
        modelo.nome = "Aviso de ensaio"
        modelo.assunto = "Atenção ao horário"
        modelo.save()
        for termo in ("ENSAIO", "horario"):
            resposta = self.client.get(reverse("cadastros:emails"), {"q": termo})
            self.assertContains(resposta, "Aviso de ensaio")
            self.assertNotContains(resposta, "Evento adiado")

    def test_lista_tem_todos_os_modelos_do_sistema(self):
        r = self.client.get(reverse("cadastros:emails"))
        self.assertContains(r, "Modelos de e-mail")
        for nome in ("Confirmação do pedido com ingresso", "Evento adiado", "Cupons do kit", "Cortesia", "Acesso à equipe",
                     "Lembrete antes do evento", "Reembolso concluído"):
            self.assertContains(r, nome)
        self.assertEqual(ModeloEmail.objects.filter(sistema=True).count(), len(md._padroes()))
        self.client.force_login(membro("paulo@expressar.test", Perfil.PRODUTOR))
        self.assertEqual(self.client.get(reverse("cadastros:emails")).status_code, 200)
        self.client.force_login(membro("eva@expressar.test", Perfil.PORTARIA))
        self.assertEqual(self.client.get(reverse("cadastros:emails")).status_code, 403)

    def test_todos_os_modelos_abrem_com_as_variaveis(self):
        md.garantir_todos()
        for m in ModeloEmail.objects.all():
            self.assertEqual(self.client.get(reverse("cadastros:email", args=[m.pk])).status_code, 200, m.codigo)
            for v in md.VARIAVEIS_DO_TIPO[m.codigo]:
                self.assertIn(v, md.VARIAVEIS, m.codigo)

    def test_variavel_desconhecida_previa_e_teste(self):
        m = self.modelo(C.CONFIRMACAO_PEDIDO)
        url = reverse("cadastros:email", args=[m.pk])
        r = self.client.post(url, {"acao": "salvar", "assunto": "Oi {nome}", "corpo": "Seu {ingresso} e {link_ingresso}"})
        self.assertContains(r, "no texto, linha 1: {ingresso}")
        # Plano de UX, B4: maiúscula ou espaço entre chaves também é apontado, com o lugar.
        r = self.client.post(url, {"acao": "salvar", "assunto": "Oi {Nome}", "corpo": "Linha 1\nSeu { evento }"})
        self.assertContains(r, "no assunto: {Nome}")
        self.assertContains(r, "no texto, linha 2: { evento }")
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
        # Plano de UX, B4: o primeiro clique só pergunta, mostra o modelo e mantém o texto digitado.
        r = self.client.post(url, {"acao": "restaurar", "assunto": "Rascunho não salvo", "corpo": "Texto digitado"})
        self.assertContains(r, "Restaurar o texto padrão de “Confirmação do pedido com ingresso”?", html=False)
        self.assertContains(r, "Rascunho não salvo")
        self.assertContains(r, "Editado")
        m.refresh_from_db()
        self.assertEqual(m.assunto, "Expressar: {evento}")
        self.client.post(url, {"acao": "restaurar", "confirmar": "1"})
        m.refresh_from_db()
        self.assertEqual(m.assunto, "Ingresso de {nome_curto} · {quando_curto} · #{pedido}")
        self.assertContains(self.client.get(url), '<span class="selo">Padrão</span>', html=False)
        r = self.client.post(url, {"acao": "excluir", "confirmar": "1"}, follow=True)
        self.assertContains(r, "Modelos do sistema podem ser editados, mas não excluídos.")

    def test_teste_sem_servidor_de_email_explica_e_mantem_o_texto(self):
        m = self.modelo(C.CONFIRMACAO_PEDIDO)
        url = reverse("cadastros:email", args=[m.pk])
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("smtp fora")):
            r = self.client.post(url, {"acao": "teste", "assunto": "Oi {nome}", "corpo": "Texto em edição {evento}"}, follow=True)
        self.assertContains(r, "O e-mail de teste não saiu")
        self.assertContains(r, "Texto em edição {evento}")

    def test_personalizado_criar_e_excluir(self):
        r = self.client.post(reverse("cadastros:emails"), {"acao": "novo"})
        m = ModeloEmail.objects.get(codigo=C.PERSONALIZADO)
        self.assertRedirects(r, reverse("cadastros:email", args=[m.pk]))
        self.client.post(reverse("cadastros:email", args=[m.pk]), {"acao": "salvar", "nome": "Agradecimento", "ativo": "1",
                                                                  "assunto": "Obrigado, {nome}", "corpo": "Até o próximo {evento}!"})
        m.refresh_from_db()
        self.assertEqual(m.nome, "Agradecimento")
        c = ComunicacaoAgendada.objects.create(evento=self.e, modelo=m, gatilho="apos_evento", deslocamento=12)
        r = self.client.post(reverse("cadastros:email", args=[m.pk]), {"acao": "excluir", "confirmar": "1"}, follow=True)
        self.assertContains(r, "está em uma comunicação agendada")
        c.delete()
        self.assertContains(self.client.post(reverse("cadastros:email", args=[m.pk]), {"acao": "excluir"}),
                            "Excluir o modelo “Agradecimento”?", html=False)
        self.assertTrue(ModeloEmail.objects.filter(pk=m.pk).exists())
        self.client.post(reverse("cadastros:email", args=[m.pk]), {"acao": "excluir", "confirmar": "1"})
        self.assertFalse(ModeloEmail.objects.filter(pk=m.pk).exists())

    def test_acesso_da_equipe_usa_o_modelo_e_vai_para_o_log(self):
        m = self.modelo(C.CONVITE_EQUIPE)
        md.salvar(m, m.nome, "Bem-vinda à Expressar", "Oi, {nome}! {quem} chamou você. Aceite: {link}", self.adm)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("configuracoes:equipe_novo"),
                             {"nome": "Eva Martins", "email": "eva@expressar.test", "perfis": ["portaria"], "ativo": "1",
                              "linha": [self.e.pk], "portaria": [self.e.pk]})
        self.assertEqual(mail.outbox[0].subject, "Bem-vinda à Expressar")
        self.assertIn("Oi, Eva Martins!", mail.outbox[0].body)
        self.assertIn("/acesso/", mail.outbox[0].body)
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
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("smtp fora")):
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


class Pagamento(Pago):
    def gerar_pix(self):
        pedido = self.ate_pagamento(1, 0)
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("pedidos:pagamento", args=[pedido.numero]), {"acao": "pix"})
        pedido.refresh_from_db()
        return pedido

    def test_aguardando_pagamento_com_link_e_horario(self):
        pedido = self.gerar_pix()
        self.assertEqual(len(mail.outbox), 1)
        m = mail.outbox[0]
        self.assertEqual((m.to, m.subject), (["maria@exemplo.test"], f"Pagamento pendente · 1 ingresso · #{pedido.numero}"))
        self.assertIn(reverse("pedidos:pagamento", args=[pedido.numero]), m.body)
        self.assertIn(datas.exibir(pedido.pagamento_expira_em, self.e.fuso_horario), m.body)
        self.assertTrue(EnvioEmail.objects.filter(pedido=pedido, modelo__codigo=C.AGUARDANDO_PAGAMENTO, situacao="enviado").exists())

    def test_pix_expirado_uma_vez_e_reserva_sem_pix_nao_avisa(self):
        pedido = self.gerar_pix()
        mail.outbox.clear()
        depois = pedido.pagamento_expira_em + timedelta(minutes=1)
        with self.captureOnCommitCallbacks(execute=True):
            self.assertTrue(expirar_pedido(pedido.pk, depois))
            self.assertFalse(expirar_pedido(pedido.pk, depois))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, f"Prazo do Pix encerrado · #{pedido.numero}")
        self.assertIn(reverse("pedidos:pagamento", args=[pedido.numero]), mail.outbox[0].body)  # põe os ingressos de novo no carrinho
        # Reserva que vence antes de gerar o Pix não manda e-mail.
        Pedido.objects.filter(comprador__email="maria@exemplo.test").exclude(pk=pedido.pk).delete()
        self.adicionar(1, 0)
        _, reserva = self.continuar()
        mail.outbox.clear()
        with self.captureOnCommitCallbacks(execute=True):
            self.assertTrue(expirar_pedido(reserva.pk, reserva.reserva_expira_em + timedelta(minutes=1)))
        self.assertEqual(mail.outbox, [])


class UsosDoKit(ComKitAVenda):
    def test_7_e_1_dia_antes_do_fim_das_vendas(self):
        pedido = self.reservar(1)
        self.client.post(reverse("pedidos:kit_pedido", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-k", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        agora = timezone.now()
        fim = agora + timedelta(days=10)
        JanelaVenda.objects.update_or_create(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS, defaults={
            "modo": JanelaVenda.Modo.POR_DATA, "estado_manual": "", "inicio": agora - timedelta(days=1), "fim": fim})
        mail.outbox.clear()
        self.assertEqual(lembretes.lembrar_usos_kit(agora), 0)  # faltam 10 dias
        self.assertEqual(lembretes.lembrar_usos_kit(fim - timedelta(days=6)), 1)
        m = mail.outbox[0]
        self.assertEqual((m.to, m.subject), (["maria@exemplo.test"], f"{self.e.nome}: ainda restam usos no seu kit"))
        self.assertIn("Você ainda tem 15 uso(s)", m.body)
        self.assertIn(datas.exibir(fim, self.e.fuso_horario), m.body)
        self.assertEqual(lembretes.lembrar_usos_kit(fim - timedelta(days=5)), 0)  # 7 dias: uma vez só
        self.assertEqual(lembretes.lembrar_usos_kit(fim - timedelta(hours=20)), 1)  # 1 dia
        self.assertEqual(lembretes.lembrar_usos_kit(fim + timedelta(hours=1)), 0)  # vendas encerradas
