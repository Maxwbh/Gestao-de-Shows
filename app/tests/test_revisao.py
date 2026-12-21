"""Revisão profunda (21/12/2026): correções de permissão, dinheiro e entradas que davam erro 500."""
import re
from datetime import timedelta

from django.core import mail
from django.urls import reverse
from django.utils import timezone

from contas.models import Perfil, Usuario
from financeiro import painel
from financeiro import reembolsos as rb
from financeiro.models import Chargeback, Reembolso
from ingressos.servicos import ler_dinheiro
from pedidos.models import Pedido
from tests.test_chargeback import Base as ComCartaoPago
from tests.test_compra import SENHA
from tests.test_eventos import membro


class Dinheiro(ComCartaoPago):
    def test_valores_absurdos_sao_recusados_sem_erro(self):
        for texto in ("Infinity", "NaN", "1e30", "-inf", "99999999999", "sNaN"):
            self.assertIsNone(ler_dinheiro(texto), texto)
        self.assertEqual(str(ler_dinheiro("1.234,56")), "1234.56")
        self.assertEqual(str(ler_dinheiro("80.5")), "80.50")

    def test_chargeback_com_valor_invalido_nao_quebra(self):
        r = self.registrar(valor="NaN")
        self.assertContains(r, "Informe o valor contestado")
        self.assertFalse(Chargeback.objects.exists())


class ChargebackEReembolso(ComCartaoPago):
    def test_chargeback_recusado_com_reembolso_em_andamento(self):
        item = self.pedido.itens.first()
        rb.solicitar(self.pedido, [item.pk], self.u, "Desisti", timezone.now())
        r = self.registrar()
        self.assertContains(r, "tem reembolso em andamento")
        self.assertFalse(Chargeback.objects.exists())

    def test_reembolso_aberto_antes_nao_e_aprovado_em_chargeback(self):
        item = self.pedido.itens.first()
        reembolso = rb.solicitar(self.pedido, [item.pk], self.u, "Desisti", timezone.now())
        Pedido.objects.filter(pk=self.pedido.pk).update(situacao=Pedido.Situacao.CHARGEBACK)  # registrado antes da correção
        reembolso.refresh_from_db()
        if reembolso.situacao == Reembolso.Situacao.SOLICITADO:
            with self.assertRaisesMessage(rb.ReembolsoRecusado, "chargeback"):
                rb.aprovar(reembolso, self.adm, timezone.now())

    def test_painel_nao_desconta_reembolso_de_pedido_em_chargeback(self):
        dois = self.pedido
        item = dois.itens.first()
        r = rb.manual(dois, [item.pk], self.adm, "Pedido da cliente", timezone.now())
        Reembolso.objects.filter(pk=r.pk).update(situacao=Reembolso.Situacao.CONCLUIDO, concluido_em=timezone.now())
        Pedido.objects.filter(pk=dois.pk).update(situacao=Pedido.Situacao.CHARGEBACK)
        resultado = painel.resultado(self.e, painel.Periodo())
        self.assertGreaterEqual(resultado.pagos - resultado.reembolsos, 0)
        self.assertEqual(resultado.reembolsos, 0)

    def test_tentar_de_novo_sem_pix_pago_vai_para_o_banco(self):
        item = self.pedido.itens.first()
        r = rb.manual(self.pedido, [item.pk], self.adm, "Pedido da cliente", timezone.now())
        Reembolso.objects.filter(pk=r.pk).update(situacao=Reembolso.Situacao.FALHOU)
        r.refresh_from_db()
        rb.tentar_de_novo(r, self.adm, timezone.now())
        r.refresh_from_db()
        self.assertEqual(r.situacao, Reembolso.Situacao.FAZER_NO_BANCO)


class EventosLiberados(ComCartaoPago):
    def test_financeiro_restrito_nao_ve_reembolso_nem_chargeback_de_outro_evento(self):
        item = self.pedido.itens.first()
        reembolso = rb.solicitar(self.pedido, [item.pk], self.u, "Desisti", timezone.now())
        fabi = membro("fabiana@expressar.test", Perfil.FINANCEIRO)
        fabi.membro_equipe.eventos_permitidos.set([self.evento("Outro evento")])
        self.client.force_login(fabi)
        self.assertEqual(self.client.get(reverse("financeiro:reembolso", args=[reembolso.pk])).status_code, 404)
        self.assertNotContains(self.client.get(reverse("financeiro:reembolsos") + "?f=todos"), f"#{self.pedido.numero}")
        r = self.client.get(reverse("financeiro:chargeback_novo") + f"?pedido={self.pedido.numero}")
        self.assertContains(r, "não encontrado")
        # Com o evento liberado, vê.
        fabi.membro_equipe.eventos_permitidos.add(self.e)
        self.assertEqual(self.client.get(reverse("financeiro:reembolso", args=[reembolso.pk])).status_code, 200)


class Login(ComCartaoPago):
    def test_suporte_tem_o_mesmo_bloqueio(self):
        tecnico = Usuario.objects.create_user("suporte@expressar.test", SENHA, nome="Suporte", is_staff=True)
        url = reverse("admin:login")
        for _ in range(5):
            self.client.post(url, {"username": tecnico.email, "password": "errada"})
        tecnico.refresh_from_db()
        self.assertIsNotNone(tecnico.bloqueado_ate)
        r = self.client.post(url, {"username": tecnico.email, "password": SENHA})
        self.assertContains(r, "Muitas tentativas")

    def test_redefinir_a_senha_tira_o_bloqueio(self):
        maria = Usuario.objects.create_user("bloqueada@exemplo.test", SENHA, nome="Bia",
                                            bloqueado_ate=timezone.now() + timedelta(minutes=15))
        self.client.logout()
        self.client.post(reverse("password_reset"), {"email": maria.email})
        link = re.search(r"http://testserver(/senha/\S+/)", mail.outbox[-1].body).group(1)
        form = self.client.get(link, follow=True)
        nova = "outra-senha-forte-456"
        self.client.post(form.redirect_chain[-1][0], {"new_password1": nova, "new_password2": nova})
        maria.refresh_from_db()
        self.assertIsNone(maria.bloqueado_ate)
        r = self.client.post(reverse("login"), {"username": maria.email, "password": nova})
        self.assertEqual(r.status_code, 302)


class EntradasForjadas(ComCartaoPago):
    def test_acoes_sem_alvo_ou_fora_da_lista_nao_dao_500(self):
        url = reverse("eventos:data_e_local", args=[self.e.pk])
        for acao in ("duplicar-99", "remover-0", "duplicar-x"):
            self.assertLess(self.client.post(url, {"acao": acao, "n_sessoes": "abc"}).status_code, 500, acao)
        url = reverse("eventos:ingresso", args=[self.e.pk])
        for dados in ({"acao": "editar"}, {"acao": "excluir"}, {"acao": "subir"}, {"acao": "salvar", "editando": "x"}):
            self.assertLess(self.client.post(url, dados).status_code, 500, dados)

    def test_numero_com_digito_especial(self):
        for url in (reverse("financeiro:chargeback_novo") + "?pedido=²", reverse("financeiro:reembolso_novo") + "?pedido=²",
                    reverse("financeiro:reembolsos") + "?evento=²"):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_assinatura_com_caractere_especial(self):
        with self.settings(COBRANCA_AVISO_SEGREDO="segredo"):
            r = self.client.post(reverse("aviso_pix"), b"{}", content_type="application/json", HTTP_X_SIGNATURE="sha256=ção")
        self.assertEqual(r.status_code, 401)
