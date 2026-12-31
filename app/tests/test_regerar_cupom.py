"""Regerar cupom de kit vazado (HU-183): busca, regeração com motivo, uso reservado que volta e permissões."""
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from contas.models import Perfil
from cupons.models import Cupom, UsoCupom
from cupons.servicos import devolver_usos
from eventos.models import JanelaVenda
from kits import regerar as rg
from kits import servicos as sv
from pagamentos.models import Cobranca
from pagamentos.servicos import processar_aviso
from pedidos.models import Pedido
from privacidade.models import RegistroAuditoria
from tests.test_eventos import membro
from tests.test_kits_compra import ComKitAVenda


class Regerar(ComKitAVenda):
    def setUp(self):
        super().setUp()
        kit = self.reservar(1)
        self.client.post(reverse("pedidos:kit_pedido", args=[kit.numero]), {"acao": "pix"})
        cobranca = Cobranca.objects.get(pedido=kit)
        with self.captureOnCommitCallbacks(execute=True):
            processar_aviso("ev-kit", cobranca.id_externo, cobranca.valor_cobrado, {}, timezone.now())
        JanelaVenda.objects.filter(evento=self.e, tipo=JanelaVenda.Tipo.INGRESSOS).update(estado_manual=JanelaVenda.Manual.ABERTA)
        self.cem = Cupom.objects.filter(kit_vendido__pedido=kit).order_by("pk").first()
        # Maria reserva 2 usos de 100% num pedido que fica aguardando pagamento.
        self.adicionar(2, 0)
        self.aplicar(self.cem)
        self.carrinho(acao="continuar")
        self.pedido = Pedido.objects.get(comprador=self.maria, tipo=Pedido.Tipo.INGRESSOS)
        self.client.force_login(self.adm)
        mail.outbox.clear()

    def aplicar(self, cupom):
        return self.client.post(reverse("pedidos:carrinho"), {"acao": "cupom", "codigo": cupom.codigo}, follow=True)

    def kits(self, **params):
        return self.client.get(reverse("eventos:kits", args=[self.e.pk]), params)

    def regerar(self, motivo="Código divulgado em grupo de WhatsApp"):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(reverse("eventos:kits", args=[self.e.pk]),
                                    {"acao": f"regerar-{self.cem.pk}", "motivo": motivo})

    def test_buscar_mostra_usos_titular_mascarado_e_regerar(self):
        r = self.kits(cupom=self.cem.codigo.lower())
        self.assertContains(r, "2 de 5 usados · restam 3")
        self.assertContains(r, "m***@exemplo.test")
        self.assertContains(r, f"#{self.pedido.numero}")
        self.assertContains(r, "regerar=1")
        r = self.kits(cupom=self.cem.codigo, regerar=1)
        self.assertContains(r, "fica <strong>Finalizado</strong>")
        self.assertContains(r, "com 3 usos")
        self.assertContains(self.kits(cupom="NAOEXISTE"), "Nenhum cupom de kit deste evento")

    def test_regerar_finaliza_cria_novo_com_restantes_avisa_e_audita(self):
        resumo_antes = sv.resumo(self.e, [sv.linha(self.kit, self.pedido.criado_em, None)])
        r = self.regerar()
        self.cem.refresh_from_db()
        novo = self.cem.substituido_por
        self.assertRedirects(r, reverse("eventos:kits", args=[self.e.pk]) + f"?cupom={novo.codigo}#busca-cupom",
                             fetch_redirect_response=False)
        self.assertEqual((self.cem.situacao, self.cem.limite_usos, self.cem.usos_feitos), ("finalizado", 2, 2))
        self.assertEqual((novo.situacao, novo.limite_usos, novo.usos_feitos, novo.titular), ("ativo", 3, 0, self.maria))
        self.assertEqual(novo.kit_vendido_id, self.cem.kit_vendido_id)
        self.assertEqual(list(novo.eventos.all()), [self.e])
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(novo.codigo, mail.outbox[0].body)
        self.assertIn(self.cem.codigo, mail.outbox[0].subject)
        reg = RegistroAuditoria.objects.get(acao="kit.regerar_cupom")
        self.assertEqual(reg.depois["motivo"], "Código divulgado em grupo de WhatsApp")
        self.assertEqual((reg.depois["antigo"], reg.depois["novo"]), (self.cem.codigo, novo.codigo))
        # A soma de usos do kit não muda; o código antigo mostra quem substituiu.
        resumo = sv.resumo(self.e, [sv.linha(self.kit, self.pedido.criado_em, None)])
        self.assertEqual((resumo["feitos"], resumo["limite"]), (resumo_antes["feitos"], resumo_antes["limite"]))
        self.assertContains(self.kits(cupom=self.cem.codigo), f"Finalizado · substituído por {novo.codigo}")
        self.assertNotContains(self.kits(cupom=self.cem.codigo), "regerar=1")

    def test_sem_motivo_nao_regera(self):
        r = self.regerar(motivo="  ")
        self.assertRedirects(r, reverse("eventos:kits", args=[self.e.pk]) + f"?cupom={self.cem.codigo}&regerar=1#busca-cupom",
                             fetch_redirect_response=False)
        self.cem.refresh_from_db()
        self.assertEqual(self.cem.situacao, "ativo")

    def test_uso_reservado_que_volta_passa_para_o_codigo_novo_e_antigo_recusa(self):
        self.regerar()
        self.cem.refresh_from_db()
        novo = self.cem.substituido_por
        devolver_usos(list(UsoCupom.objects.filter(pedido=self.pedido)))  # Pix expirou
        self.cem.refresh_from_db()
        novo.refresh_from_db()
        self.assertEqual((self.cem.usos_feitos, self.cem.limite_usos), (0, 0))
        self.assertEqual(novo.limite_usos, 5)
        self.assertFalse(Cupom.objects.reservar_uso(self.cem.pk))
        self.assertTrue(Cupom.objects.reservar_uso(novo.pk))

    def test_meus_kits_mostra_antigo_substituido_e_novo_disponivel(self):
        self.regerar()
        self.client.force_login(self.maria)
        r = self.client.get(reverse("pedidos:meus_kits"))
        self.cem.refresh_from_db()
        self.assertContains(r, f"Substituído por {self.cem.substituido_por.codigo}")
        self.assertNotContains(r, "ilimitado")

    def test_financeiro_busca_mas_nao_regera_e_esgotado_sem_botao(self):
        self.client.force_login(membro("fin@expressar.test", Perfil.FINANCEIRO))
        r = self.kits(cupom=self.cem.codigo, regerar=1)
        self.assertContains(r, "2 de 5 usados")
        self.assertNotContains(r, "Regerar cupom")
        self.assertEqual(self.regerar().status_code, 403)
        self.client.force_login(self.adm)
        Cupom.objects.filter(pk=self.cem.pk).update(usos_feitos=5)
        self.assertNotContains(self.kits(cupom=self.cem.codigo), "regerar=1")
        with self.assertRaises(rg.RegeracaoRecusada):
            rg.regerar(self.cem.pk, "vazou", self.adm)
