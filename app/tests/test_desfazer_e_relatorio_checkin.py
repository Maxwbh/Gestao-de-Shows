"""Desfazer check-in (HU-077) e relatório de check-in (HU-103)."""
import datetime as dt
from zoneinfo import ZoneInfo

from django.urls import reverse

from pedidos.models import Ingresso
from portaria import correcoes
from portaria.models import Entrada, EntradaDesfeita, Ocorrencia, Origem
from privacidade.models import RegistroAuditoria
from tests.test_checkin import ComIngressos

SP = ZoneInfo("America/Sao_Paulo")


class ComEntrada(ComIngressos):
    def setUp(self):
        super().setUp()
        self.entrar()
        self.ler(self.inteira1.qr_token, chave="k-1")
        self.entrada = Entrada.objects.get(ingresso=self.inteira1)
        self.client.force_login(self.adm)

    def url(self, entrada=None):
        return reverse("eventos:desfazer_entrada", args=[self.e.pk, (entrada or self.entrada).pk])


class Desfazer(ComEntrada):
    def test_busca_mostra_entrada_original_e_exige_motivo(self):
        r = self.client.get(reverse("eventos:portaria", args=[self.e.pk]), {"busca": "Participante 0"})
        self.assertContains(r, "Desfazer entrada")
        self.assertContains(r, self.url())
        r = self.client.get(self.url())
        self.assertContains(r, "Participante 0")
        self.assertContains(r, "ABC0DEF")
        self.assertContains(r, "Leitor 1")
        self.assertContains(r, "Eva Martins")
        self.assertContains(r, "Leitura do QR")
        r = self.client.post(self.url(), {"motivo": "  "})
        self.assertContains(r, "Informe o motivo (pelo menos 5 letras).")
        self.assertTrue(Entrada.objects.filter(pk=self.entrada.pk).exists())

    def test_desfaz_guarda_historico_audita_e_volta_a_valer(self):
        r = self.client.post(self.url(), {"motivo": "Leitura do ingresso errado da família"}, follow=True)
        self.assertContains(r, "Entrada de Participante 0 desfeita.")
        self.assertContains(r, "0 presentes de 3 válidos")
        self.assertContains(r, "Leitura do ingresso errado da família")
        self.assertFalse(Entrada.objects.exists())
        d = EntradaDesfeita.objects.get()
        self.assertEqual((d.ingresso, d.operador, d.desfeita_por, d.origem), (self.inteira1, self.eva, self.adm, Origem.QR))
        self.inteira1.refresh_from_db()
        self.assertEqual(self.inteira1.situacao, Ingresso.Situacao.DISPONIVEL)
        a = RegistroAuditoria.objects.get(acao="portaria.desfazer_entrada")
        self.assertEqual((a.antes["ingresso"], a.depois["motivo"]), ("ABC0DEF", "Leitura do ingresso errado da família"))
        # Nova leitura valida de novo e registra uma entrada nova.
        self.entrar()
        self.assertContains(self.ler(self.inteira1.qr_token, chave="k-2"), "Entrada liberada")
        self.assertEqual(Entrada.objects.get().chave_leitura, "k-2")

    def test_cancelado_depois_continua_cancelado_e_recusa_na_leitura(self):
        Ingresso.objects.filter(pk=self.inteira1.pk).update(situacao=Ingresso.Situacao.CANCELADO)
        self.client.post(self.url(), {"motivo": "Ingresso cancelado depois da entrada"})
        self.inteira1.refresh_from_db()
        self.assertEqual(self.inteira1.situacao, Ingresso.Situacao.CANCELADO)
        self.entrar()
        self.assertContains(self.ler(self.inteira1.qr_token, chave="k-3"), "Ingresso cancelado")

    def test_a_partir_da_ocorrencia_ja_utilizado(self):
        self.entrar()
        self.assertContains(self.ler(self.inteira1.qr_token, chave="k-9"), "Já utilizado")
        self.client.force_login(self.adm)
        r = self.client.get(reverse("eventos:portaria", args=[self.e.pk]))
        self.assertContains(r, f'href="{self.url()}"')

    def test_so_administrador_e_produtor_e_entrada_ja_desfeita(self):
        self.client.force_login(self.eva)
        self.assertEqual(self.client.get(self.url()).status_code, 403)
        self.client.force_login(self.produtor_portaria)
        self.client.post(self.url(), {"motivo": "Engano na leitura"})
        r = self.client.post(self.url(), {"motivo": "Engano na leitura"}, follow=True)
        self.assertContains(r, "Esta entrada já foi desfeita ou não é deste evento.")
        self.assertEqual(EntradaDesfeita.objects.count(), 1)


class Relatorio(ComEntrada):
    def test_numeros_pico_faixas_recusas_e_csv(self):
        self.entrar()
        self.ler(self.inteira2.qr_token, chave="k-2")
        self.ler("ABC1DEF", chave="k-3")  # já utilizado, por busca manual
        base = dt.datetime(2026, 12, 20, 19, 0, tzinfo=SP)
        Entrada.objects.filter(ingresso=self.inteira1).update(registrada_em=base + dt.timedelta(minutes=17))
        Entrada.objects.filter(ingresso=self.inteira2).update(registrada_em=base + dt.timedelta(minutes=29))
        Ocorrencia.objects.create(sessao=self.sessao, motivo=Ocorrencia.Motivo.FALHA_CONEXAO, operador=self.eva, origem="qr")
        self.client.force_login(self.adm)
        li = correcoes.relatorio(self.e, [self.sessao])[0]
        self.assertEqual((li["validos"], li["presentes"], li["ausentes"], li["comparecimento"]), (3, 2, 1, 67))
        self.assertEqual((li["pico"]["inicio"].strftime("%H:%M"), li["pico"]["entradas"]), ("19:15", 2))
        self.assertEqual((li["qr"], li["manual"], li["falhas"]), (2, 0, 1))
        self.assertEqual(li["recusas"], [("Já utilizado", 1)])
        url = reverse("eventos:relatorio_checkin", args=[self.e.pk])
        r = self.client.get(url)
        self.assertContains(r, "Relatório de check-in")
        self.assertContains(r, "19:15–19:30 · 2 entradas")
        self.assertContains(r, "67%")
        self.assertContains(r, "Já utilizado: 1")
        self.assertContains(r, "1 falha de conexão")
        csv = self.client.get(url, {"exportar": "csv"})
        texto = csv.content.decode()
        self.assertIn("Comparecimento (%)", texto)
        self.assertIn(";3;2;1;67;19:15–19:30;2;2;0;1;1;0", texto)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="checkin.relatorio_exportar").exists())
        self.assertContains(self.client.get(reverse("eventos:portaria", args=[self.e.pk])), url)

    def test_desfeita_aparece_e_portaria_nao_ve(self):
        correcoes.desfazer(self.e, self.entrada.pk, "Engano na leitura", self.adm, self.entrada.registrada_em)
        li = correcoes.relatorio(self.e, [self.sessao])[0]
        self.assertEqual((li["presentes"], li["desfeitas"], li["pico"]), (0, 1, None))
        self.client.force_login(self.eva)
        self.assertEqual(self.client.get(reverse("eventos:relatorio_checkin", args=[self.e.pk])).status_code, 403)
