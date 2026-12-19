"""Borderô por sessão (HU-194): bilheteria, reembolsos, público, PDF e CSV."""
from datetime import timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone

from contas.models import Perfil
from eventos import bordero as bd
from eventos.models import Sessao
from financeiro import reembolsos as rb
from pedidos.models import Ingresso
from portaria.models import Entrada, Leitor
from privacidade.models import RegistroAuditoria
from tests.test_recebimentos import ComVendas


class Bordero(ComVendas):
    def setUp(self):
        super(ComVendas, self).setUp()
        self.pedido = self.pagar(2, 1)
        self.client.force_login(self.adm)

    def url(self, **params):
        return reverse("eventos:bordero", args=[self.e.pk]) + ("?" + "&".join(f"{k}={v}" for k, v in params.items()) if params else "")

    def calc(self):
        return bd.calcular(self.e, [self.sessao], timezone.now())

    def test_tela_com_ingressos_meias_e_total(self):
        b = self.calc()
        self.assertEqual((b.validos, b.meias, b.bruta, b.pago_validos, b.resultado), (3, 1, 200, 200, 200))
        r = self.client.get(self.url(sessao=self.sessao.pk))
        self.assertContains(r, "Borderô · Sessão de")
        self.assertContains(r, "Parcial")
        self.assertContains(r, "R$ 200,00")
        self.assertContains(r, "aria-current=\"page\">Borderô")

    def test_reembolso_concluido_sai_dos_validos_e_entra_no_fechamento(self):
        with self.captureOnCommitCallbacks(execute=True):
            rb.manual(self.pedido, [self.pedido.itens.first().pk], self.adm, "Teste", timezone.now())
        b = self.calc()
        self.assertEqual((b.validos, b.reembolsados_n, b.reembolsados_pago, b.devolvido), (2, 1, 80, 80))
        self.assertEqual(b.resultado, Decimal("120"))

    def test_publico_pelo_checkin_e_final_depois_da_sessao(self):
        ingresso = Ingresso.objects.filter(item__pedido=self.pedido).first()
        leitor = Leitor.objects.create(evento=self.e, nome="Leitor 1", identificador_aparelho="cel-1")
        Entrada.objects.create(ingresso=ingresso, sessao=self.sessao, leitor=leitor, operador=self.adm, origem="qr", chave_leitura="k1")
        Sessao.objects.filter(pk=self.sessao.pk).update(inicio=timezone.now() - timedelta(hours=6))
        self.sessao.refresh_from_db()
        b = self.calc()
        self.assertEqual((b.presentes, b.presentes_qr, b.ausentes, b.parcial), (1, 1, 2, False))
        r = self.client.get(self.url(sessao=self.sessao.pk, formato="csv"))
        texto = r.content.decode("utf-8-sig")
        self.assertIn("Final · Emitido em", texto)
        self.assertIn("Público presente (check-in);1", texto)
        self.assertIn("Resultado da bilheteria;200,00", texto)

    def test_pdf_para_assinar_e_auditoria(self):
        r = self.client.get(self.url(formato="pdf"))
        self.assertEqual(r["Content-Type"], "application/pdf")
        self.assertIn("bordero-", r["Content-Disposition"])
        self.assertTrue(r.content.startswith(b"%PDF"))
        self.assertTrue(RegistroAuditoria.objects.filter(acao="evento.bordero").exists())

    def test_financeiro_ve_e_comprador_nao(self):
        self.client.force_login(self.membro(Perfil.FINANCEIRO, "fin@exemplo.test"))
        self.assertEqual(self.client.get(self.url()).status_code, 200)
        self.client.force_login(self.u)
        self.assertNotEqual(self.client.get(self.url()).status_code, 200)
