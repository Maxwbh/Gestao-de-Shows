"""Clientes e pedidos (HU-175): busca, ficha com contato mascarado, reenviar, corrigir nome e reembolso."""
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from contas.models import AcessoEspetaculo, Perfil
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos.models import Ingresso
from privacidade.models import RegistroAuditoria
from tests.test_emissao import Pago
from tests.test_eventos import membro
from tests.test_kits_compra import ComKitAVenda


class Clientes(Pago):
    def setUp(self):
        super().setUp()
        self.pedido = self.pagar(2, 0)
        self.client.force_login(self.adm)
        self.maria = self.pedido.comprador
        self.url = reverse("cadastros:cliente", args=[self.maria.pk])
        mail.outbox.clear()

    def test_busca_por_nome_email_cpf_pedido_e_participante(self):
        lista = reverse("cadastros:clientes")
        for q in ("Maria", "maria@exemplo", "529.982", f"#{self.pedido.numero}", "Participante 2"):
            r = self.client.get(lista, {"q": q})
            self.assertContains(r, "Maria Souza", msg_prefix=q)
            self.assertContains(r, "m***@exemplo.test")
            self.assertContains(r, "***.982.247-**")
            self.assertNotContains(r, "maria@exemplo.test")
        self.assertContains(self.client.get(lista, {"q": "ninguem"}), "Nenhum cliente encontrado.")
        # Plano de UX, B1: sem diferenciar acento, e a ficha volta para a mesma pesquisa.
        self.maria.nome = "Maria Conceição Souza"
        self.maria.save(update_fields=["nome"])
        self.assertContains(self.client.get(lista, {"q": "conceicao"}), "Maria Conceição Souza")
        self.assertContains(self.client.get(self.url), f'href="{lista}?q=conceicao"')

    def test_ficha_mascarada_e_revelar_fica_na_auditoria(self):
        r = self.client.get(self.url)
        self.assertContains(r, f"Pedido #{self.pedido.numero}")
        self.assertContains(r, "Participante 1")
        self.assertContains(r, "(31) *****-4321")
        self.assertNotContains(r, "529.982.247-25")
        self.assertContains(r, "Abrir reembolso")
        r = self.client.post(self.url, {"acao": "revelar"})
        self.assertContains(r, "529.982.247-25")
        self.assertContains(r, "maria@exemplo.test")
        self.assertContains(r, "(31) 98765-4321")
        self.assertTrue(RegistroAuditoria.objects.filter(acao="cliente.revelar_contato", objeto_id=str(self.maria.pk)).exists())

    def test_ficha_mostra_a_versao_da_politica_aceita(self):
        """Plano de UX, B8: a versão aceita aparece na ficha, não só no banco."""
        from django.utils import timezone

        from cadastros.models import TextoLegal, VersaoTextoLegal
        from pedidos.models import AceitePolitica

        v = VersaoTextoLegal.objects.create(tipo=TextoLegal.POLITICA_EVENTO, versao=3, titulo="Política do evento",
                                            texto="x", situacao="publicada")
        AceitePolitica.objects.create(pedido=self.pedido, versao=v, aceito_em=timezone.now())
        self.assertContains(self.client.get(self.url), "Política aceita: Política do evento, versão 3")

    def test_reenviar_ingresso_mostra_destinatario_mascarado(self):
        ing = Ingresso.objects.filter(item__pedido=self.pedido).order_by("pk").first()
        # Plano de UX, B1: o primeiro clique mostra pedido, sessão e destinatário mascarado e não envia.
        r = self.client.post(self.url, {"acao": "reenviar-ingresso", "alvo": ing.pk})
        self.assertContains(r, f"Reenviar o ingresso {ing.codigo_curto}?")
        self.assertContains(r, f"Pedido #{self.pedido.numero}")
        self.assertContains(r, "Para: p***@exemplo.test")
        from comum import datas

        self.assertContains(r, datas.exibir(ing.sessao.inicio, ing.sessao.evento_local.evento.fuso_horario))  # fuso do evento
        self.assertEqual(mail.outbox, [])
        r = self.client.post(self.url, {"acao": "reenviar-ingresso", "alvo": ing.pk, "confirmar": "1"}, follow=True)
        self.assertContains(r, "Ingresso reenviado para p***@exemplo.test.")
        self.assertEqual(mail.outbox[0].to, ["p1@exemplo.test"])
        self.assertTrue(RegistroAuditoria.objects.filter(acao="cliente.reenviar_ingresso").exists())

    def test_corrigir_nome_com_motivo_ate_o_checkin(self):
        ing = Ingresso.objects.filter(item__pedido=self.pedido).order_by("pk").first()
        nome_antes = ing.participante_nome  # a ordem de emissão não acompanha a ordem dos participantes
        self.assertContains(self.client.get(self.url, {"corrigir": ing.pk}), "Nome correto")
        r = self.client.post(self.url, {"acao": "corrigir-nome", "alvo": ing.pk, "nome": "Ana Clara Souza", "motivo": ""})
        self.assertContains(r, "Informe o motivo da correção.")
        r = self.client.post(self.url, {"acao": "corrigir-nome", "alvo": ing.pk, "nome": "Ana Clara Souza",
                                        "motivo": "Nome digitado errado"}, follow=True)
        self.assertContains(r, "Nome do participante corrigido.")
        ing.refresh_from_db()
        self.assertEqual((ing.participante_nome, ing.item.participante_nome), ("Ana Clara Souza", "Ana Clara Souza"))
        log = RegistroAuditoria.objects.get(acao="cliente.corrigir_nome")
        self.assertEqual((log.antes["nome"], log.motivo), (nome_antes, "Nome digitado errado"))
        Ingresso.objects.filter(pk=ing.pk).update(situacao="usado")
        r = self.client.post(self.url, {"acao": "corrigir-nome", "alvo": ing.pk, "nome": "Outra", "motivo": "x"}, follow=True)
        self.assertContains(r, "só pode ser corrigido até o check-in")

    def test_permissoes_e_produtor_so_ve_os_seus_eventos(self):
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        self.client.force_login(paulo)
        r = self.client.get(self.url)
        self.assertContains(r, "Maria Souza")
        self.assertNotContains(r, "Abrir reembolso")  # reembolso é do Financeiro
        # Produtor tem abrangência de sistema (A1): um vínculo antigo com outro evento não esconde a cliente.
        AcessoEspetaculo.objects.create(membro=paulo.membro_equipe, evento=self.evento("Outro evento"), perfil=Perfil.PORTARIA)
        self.assertContains(self.client.get(reverse("cadastros:clientes")), "Maria Souza")
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.client.force_login(membro("eva@expressar.test", Perfil.PORTARIA))
        self.assertEqual(self.client.get(reverse("cadastros:clientes")).status_code, 403)


class ClienteComKit(ComKitAVenda):
    def test_ficha_mostra_cupons_e_reenvia(self):
        pedido = self.reservar(1)
        self.client.post(reverse("pedidos:kit_pedido", args=[pedido.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=pedido)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-k", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        self.client.force_login(self.adm)
        url = reverse("cadastros:cliente", args=[self.maria.pk])
        r = self.client.get(url)
        self.assertContains(r, "Kit Família")
        self.assertContains(r, "0 de 5 usados")
        mail.outbox.clear()
        self.assertContains(self.client.post(url, {"acao": "reenviar-cupons", "alvo": pedido.pk}), "Reenviar os cupons do pedido")
        self.assertEqual(mail.outbox, [])
        r = self.client.post(url, {"acao": "reenviar-cupons", "alvo": pedido.pk, "confirmar": "1"}, follow=True)
        self.assertContains(r, "Cupons reenviados para m***@exemplo.test.")
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("seus cupons", mail.outbox[0].subject)
