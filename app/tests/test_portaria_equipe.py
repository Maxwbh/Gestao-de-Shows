"""Aba Portaria (E06, HU-176, HU-075): equipe por evento, validade, revogação, presença e ocorrências."""
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from contas.models import Perfil
from pedidos.models import Ingresso
from portaria import equipe as eq
from portaria.models import AcessoPortaria, Entrada, Leitor, Ocorrencia
from privacidade.models import RegistroAuditoria
from tests.test_eventos import membro
from tests.test_painel_evento import ComVendas


class ComEquipe(ComVendas):
    def setUp(self):
        super().setUp()
        self.eva = membro("eva@expressar.test", Perfil.PORTARIA)
        self.eva.nome = "Eva Martins"
        self.eva.save()
        self.produtor_portaria = membro("prod@expressar.test", Perfil.PRODUTOR)

    def url(self):
        return reverse("eventos:portaria", args=[self.e.pk])

    def adicionar(self, usuario=None, portao=""):
        self.client.force_login(self.adm)
        return self.client.post(self.url(), {"acao": "adicionar", "usuario": (usuario or self.eva).pk, "portao": portao},
                                follow=True)


class Equipe(ComEquipe):
    def test_adiciona_so_perfil_portaria_com_validade_24h_apos_a_ultima_sessao(self):
        self.assertEqual(list(eq.disponiveis(self.e)), [self.eva])
        r = self.adicionar(portao="Portão B")
        self.assertContains(r, "Eva Martins entrou na equipe da portaria")
        a = AcessoPortaria.objects.get(evento=self.e, usuario=self.eva)
        self.assertEqual(a.valido_ate, self.sessao.inicio + timedelta(hours=24))
        self.assertEqual(a.portao, "Portão B")
        self.assertTrue(RegistroAuditoria.objects.filter(evento=self.e, acao="portaria.adicionar").exists())
        self.assertEqual(list(eq.disponiveis(self.e)), [])

        r = self.adicionar(usuario=self.produtor_portaria)
        self.assertContains(r, "Escolha uma pessoa da equipe com perfil Portaria.")

    def test_validade_acompanha_o_termino_da_sessao(self):
        self.adicionar()
        termino = self.sessao.inicio + timedelta(hours=3)
        type(self.sessao).objects.filter(pk=self.sessao.pk).update(termino=termino)
        self.client.get(self.url())
        a = AcessoPortaria.objects.get(evento=self.e, usuario=self.eva)
        self.assertEqual(a.valido_ate, termino + timedelta(hours=24))

    def test_revogar_e_readicionar(self):
        self.adicionar()
        a = AcessoPortaria.objects.get(evento=self.e, usuario=self.eva)
        r = self.client.post(self.url(), {"acao": f"revogar-{a.pk}"}, follow=True)
        self.assertContains(r, "Acesso de Eva Martins revogado.")
        self.assertContains(r, "Revogado")
        a.refresh_from_db()
        self.assertIsNotNone(a.revogado_em)
        self.assertEqual(a.revogado_por, self.adm)
        r = self.client.post(self.url(), {"acao": f"revogar-{a.pk}"}, follow=True)
        self.assertContains(r, "Este acesso já foi revogado.")
        self.adicionar()
        a.refresh_from_db()
        self.assertIsNone(a.revogado_em)
        self.assertEqual(AcessoPortaria.objects.count(), 1)

    def test_evento_encerrado_nao_aceita_equipe(self):
        with self.assertRaises(eq.AcessoRecusado):
            eq.adicionar(self.e, [self.sessao], self.eva.pk, "", self.adm, self.sessao.inicio + timedelta(hours=25))

    def test_perfis(self):
        self.client.force_login(membro("fin@expressar.test", Perfil.FINANCEIRO))
        self.assertEqual(self.client.get(self.url()).status_code, 403)
        self.client.force_login(self.eva)
        self.assertEqual(self.client.get(self.url()).status_code, 403)
        self.client.force_login(self.adm)
        r = self.client.get(reverse("eventos:painel", args=[self.e.pk]))
        self.assertContains(r, self.url())


class Presenca(ComEquipe):
    def test_validos_presentes_faltam_e_recusas(self):
        p = self.pedido(3)
        itens = list(p.itens.order_by("pk"))
        ingressos = [Ingresso.objects.create(item=i, sessao=self.sessao, codigo_curto=f"COD{n}", qr_token=f"t{n}",
                                             participante_nome=f"P{n}", participante_email=f"p{n}@exemplo.test",
                                             situacao=Ingresso.Situacao.DISPONIVEL) for n, i in enumerate(itens)]
        Ingresso.objects.filter(pk=ingressos[2].pk).update(situacao=Ingresso.Situacao.CANCELADO)
        leitor = Leitor.objects.create(evento=self.e, nome="Leitor 1", identificador_aparelho="cel-1")
        Entrada.objects.create(ingresso=ingressos[0], sessao=self.sessao, leitor=leitor, operador=self.eva, origem="qr",
                               chave_leitura="k1")
        Ocorrencia.objects.create(sessao=self.sessao, ingresso=ingressos[0], motivo=Ocorrencia.Motivo.JA_UTILIZADO,
                                  leitor=leitor, operador=self.eva, origem="qr")
        Ocorrencia.objects.create(sessao=self.sessao, motivo=Ocorrencia.Motivo.FALHA_CONEXAO, operador=self.eva, origem="qr")
        li = eq.presenca([self.sessao])[0]
        self.assertEqual((li["validos"], li["presentes"], li["faltam"], li["recusas"], li["percentual"]), (2, 1, 1, 1, 50))
        self.client.force_login(self.adm)
        r = self.client.get(self.url())
        self.assertContains(r, "1 presente de 2 válidos")
        self.assertContains(r, "Já utilizado")
        self.assertContains(r, "Falha de conexão")
        self.assertContains(r, "COD0")

    def test_sem_equipe_e_sem_ocorrencias(self):
        self.client.force_login(self.adm)
        r = self.client.get(self.url())
        self.assertContains(r, "Ninguém na equipe da portaria deste evento ainda.")
        self.assertContains(r, "Nenhuma recusa ou falha registrada.")
        self.assertContains(r, "Eva Martins")  # na lista para adicionar
        self.assertTrue(timezone.now() < eq.fim_do_acesso([self.sessao]))
