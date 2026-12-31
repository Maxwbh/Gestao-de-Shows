"""Incentivo à cultura, lote B: cortesias para entidades (HU-193), relatório de democratização (HU-195)
e ações formativas com lista de presença (HU-196)."""
from datetime import timedelta
from unittest import mock

from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from comunicacao.models import EnvioEmail
from eventos.models import Sessao
from incentivo import entidades as ent
from incentivo import relatorio as rel
from incentivo.models import AcaoFormativa, Entidade, EventoIncentivado, InscricaoAcao, LoteCortesia, MedidaAcesso
from pedidos.models import Ingresso
from privacidade.models import RegistroAuditoria
from tests.test_incentivo import Base
from tests.test_produtora import RECEITA

PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00"
       b"\x00\rIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82")


class ComEntidade(Base):
    def setUp(self):
        super().setUp()
        self.marcar()
        self.escola = Entidade.objects.create(nome="Escola Estadual Monsenhor Messias", responsavel="Diretora Fictícia",
                                              email="escola@exemplo.test", tipo=Entidade.Tipo.ESCOLA_PUBLICA)

    def lote(self, quantidade=3, **extra):
        r = self.client.post(reverse("incentivo:lotes", args=[self.e.pk]), {
            "entidade": self.escola.pk, "sessao": self.sessao.pk, "quantidade": quantidade, "cota": "social", **extra})
        return r, LoteCortesia.objects.order_by("-pk").first()


class Entidades(Base):
    def test_busca_combina_situacao_com_nome_responsavel_ou_cnpj(self):
        url = reverse("incentivo:entidades")
        Entidade.objects.create(nome="Escola São Lucas", responsavel="Marina", cnpj="12345678000195", ativo=False)
        Entidade.objects.create(nome="Escola Central")
        for termo in ("sao lucas", "marina", "12.345.678/0001-95"):
            with self.subTest(termo=termo):
                self.assertNotContains(self.client.get(url, {"q": termo}), "Escola São Lucas")
                resposta = self.client.get(url, {"q": termo, "situacao": "todas"})
                self.assertContains(resposta, "Escola São Lucas")
                self.assertNotContains(resposta, "Escola Central")
                self.assertContains(resposta, "Limpar filtros")

    def test_cadastro_com_busca_do_cnpj(self):
        cache.clear()
        url = reverse("incentivo:nova_entidade")
        with mock.patch("comum.cnpj._get", return_value=RECEITA):
            r = self.client.post(url, {"acao": "buscar-cnpj", "cnpj": "12345678000195", "nome": "", "tipo": "outra"})
        self.assertContains(r, 'value="EXPRESSAR"')
        r = self.client.post(url, {"acao": "salvar", "cnpj": "12.345.678/0001-95", "nome": "Expressar Social",
                                   "tipo": "entidade_social", "email": "x"})
        self.assertContains(r, "E-mail inválido")
        self.client.post(url, {"acao": "salvar", "cnpj": "12.345.678/0001-95", "nome": "Expressar Social", "tipo": "entidade_social"})
        e = Entidade.objects.get()
        self.assertEqual(e.cnpj, "12345678000195")
        self.assertTrue(RegistroAuditoria.objects.filter(acao="incentivo.entidade_criar").exists())
        self.assertContains(self.client.get(reverse("incentivo:entidades")), "Expressar Social")
        # Plano de UX, B3: CNPJ repetido aponta a entidade existente; ativar/inativar vai para a auditoria.
        r = self.client.post(url, {"acao": "salvar", "cnpj": "12345678000195", "nome": "Outra", "tipo": "entidade_social"})
        self.assertContains(r, "Este CNPJ já está na entidade “Expressar Social”", html=False)
        self.assertEqual(Entidade.objects.count(), 1)
        self.client.post(reverse("incentivo:entidade", args=[e.pk]), {"acao": "inativar"})
        a = RegistroAuditoria.objects.get(acao="incentivo.entidade_inativar")
        self.assertEqual((a.antes, a.depois["ativo"]), ({"ativo": True}, False))


class Lotes(ComEntidade):
    def test_lote_emite_ingressos_reserva_lugares_e_conta_na_cota(self):
        antes = Sessao.objects.get(pk=self.sessao.pk).ocupados
        r, lote = self.lote(3)
        self.assertRedirects(r, reverse("incentivo:lote", args=[lote.pk]))
        self.assertEqual(Sessao.objects.get(pk=self.sessao.pk).ocupados, antes + 3)
        self.assertEqual(ent.numeros(lote), {"emitidos": 3, "resgatados": 0, "presentes": 0, "cancelados": 0})
        self.assertEqual(set(ent.ingressos(lote).values_list("situacao", flat=True)), {"disponivel"})
        self.assertEqual(len(mail.outbox), 0)  # sem e-mail por ingresso
        from incentivo import servicos as sv

        self.assertEqual({x.chave: x.realizado for x in sv.plano(self.e).cotas}["social"], 3)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="incentivo.lote_gerar").exists())

    def test_link_da_entidade_preenche_nomes_e_baixa_pdf(self):
        _, lote = self.lote(2)
        self.client.logout()
        url = ent.link(lote).replace("http://localhost:8000", "")
        tela = self.client.get(url)
        self.assertContains(tela, "Cortesias para Escola Estadual Monsenhor Messias")
        primeiro = ent.ingressos(lote).first()
        self.client.post(url, {f"nome-{primeiro.pk}": "Ana Aluna"})
        primeiro.refresh_from_db()
        self.assertEqual(primeiro.participante_nome, "Ana Aluna")
        self.assertEqual(ent.numeros(lote)["resgatados"], 1)
        pdf = self.client.get(url + "?pdf=1")
        self.assertTrue(pdf.content.startswith(b"%PDF"))
        self.assertEqual(self.client.get(url[:-3] + "xyz/").status_code, 404)

    def test_presenca_liberar_e_redistribuir_na_mesma_cota(self):
        _, lote = self.lote(3)
        usado = ent.ingressos(lote).first()
        Ingresso.objects.filter(pk=usado.pk).update(situacao=Ingresso.Situacao.USADO)
        url = reverse("incentivo:lote", args=[lote.pk])
        self.assertContains(self.client.post(url, {"acao": "liberar"}), "Liberar sem uso")
        self.client.post(url, {"acao": "liberar", "confirmar": "1"})
        lote.refresh_from_db()
        self.assertEqual(lote.liberados, 2)
        self.assertEqual(ent.numeros(lote), {"emitidos": 1, "resgatados": 0, "presentes": 1, "cancelados": 2})
        outra = Entidade.objects.create(nome="Associação Cultural Fictícia", tipo=Entidade.Tipo.ENTIDADE_SOCIAL)
        r = self.client.post(reverse("incentivo:lotes", args=[self.e.pk]), {
            "entidade": outra.pk, "sessao": self.sessao.pk, "quantidade": 3, "cota": "social", "redistribuir": lote.pk})
        self.assertContains(r, "Redistribua até 2 ingressos")
        self.client.post(reverse("incentivo:lotes", args=[self.e.pk]), {
            "entidade": outra.pk, "sessao": self.sessao.pk, "quantidade": 2, "cota": "social", "redistribuir": lote.pk})
        novo = LoteCortesia.objects.get(entidade=outra)
        self.assertEqual(novo.redistribuido_de, lote)
        lote.refresh_from_db()
        self.assertEqual(lote.liberados, 0)
        comprovante = self.client.get(url + "?baixar=comprovante")
        self.assertTrue(comprovante.content.startswith(b"%PDF"))
        self.assertTrue(RegistroAuditoria.objects.filter(acao="incentivo.lote_liberar").exists())

    def test_sem_lugares_recusa(self):
        r, lote = self.lote(600)
        self.assertContains(r, "Informe de 1 a 500 ingressos")
        Sessao.objects.filter(pk=self.sessao.pk).update(ocupados=519)
        r = self.client.post(reverse("incentivo:lotes", args=[self.e.pk]), {
            "entidade": self.escola.pk, "sessao": self.sessao.pk, "quantidade": 5, "cota": "social"}, follow=True)
        self.assertContains(r, "não tem 5 lugares livres")
        self.assertFalse(LoteCortesia.objects.exists())


class Relatorio(ComEntidade):
    def test_relatorio_mostra_cotas_lotes_medidas_e_exporta(self):
        self.lote(2)
        url = reverse("incentivo:relatorio", args=[self.e.pk])
        self.client.post(url, {"acao": "medida", "tipo": "acessibilidade", "descricao": "Intérprete de Libras",
                               "sessao": self.sessao.pk, "foto": SimpleUploadedFile("libras.png", PNG, content_type="image/png")})
        m = MedidaAcesso.objects.get()
        self.assertTrue(m.foto.name.startswith("prestacao/"))
        self.assertEqual(self.client.get(reverse("incentivo:foto_medida", args=[m.pk])).status_code, 200)
        tela = self.client.get(url)
        self.assertContains(tela, "Relatório de democratização de acesso")
        self.assertContains(tela, "Intérprete de Libras")
        self.assertContains(tela, "Escola Estadual Monsenhor Messias")
        self.assertContains(tela, "Fora da regra")
        self.assertContains(tela, "Prazo da prestação de contas")
        self.assertContains(tela, "formato=pdf")  # borderô anexado
        csv = self.client.get(url + "?exportar=csv").content.decode("utf-8-sig")
        self.assertIn("Intérprete de Libras", csv)
        self.assertIn("Escola Estadual Monsenhor Messias", csv)
        self.assertTrue(self.client.get(url + "?exportar=pdf").content.startswith(b"%PDF"))
        self.client.force_login(self.comprador("fora@exemplo.test"))
        self.assertEqual(self.client.get(reverse("incentivo:foto_medida", args=[m.pk])).status_code, 403)

    def test_avisos_do_prazo_15_e_5_dias(self):
        inc = EventoIncentivado.objects.get(evento=self.e)
        fim = rel.prazo(self.e, inc)
        self.assertEqual(fim, self.sessao.inicio + timedelta(days=60))
        self.assertEqual(rel.avisar_prazos(fim - timedelta(days=20)), 0)
        self.assertEqual(rel.avisar_prazos(fim - timedelta(days=14, hours=1)), 1)
        self.assertEqual(rel.avisar_prazos(fim - timedelta(days=13)), 0)
        self.assertEqual(rel.avisar_prazos(fim - timedelta(days=4)), 1)
        self.assertIn("faltam 5 dias", mail.outbox[-1].subject)
        self.assertEqual(EnvioEmail.objects.filter(chave_idempotencia__startswith="incentivo:prazo").count(), 2)
        r = self.client.post(reverse("incentivo:relatorio", args=[self.e.pk]), {"acao": "avisos", "avisos_prazo": "30; 7"})
        self.assertEqual(r.status_code, 302)
        inc.refresh_from_db()
        self.assertEqual(inc.avisos_prazo, "30, 7")
        self.assertContains(self.client.post(reverse("incentivo:relatorio", args=[self.e.pk]),
                                             {"acao": "avisos", "avisos_prazo": "abc"}), "Informe os dias")


class Acoes(ComEntidade):
    def criar(self):
        dia = (timezone.now() + timedelta(days=20)).strftime("%d/%m/%Y")
        r = self.client.post(reverse("incentivo:acoes", args=[self.e.pk]), {
            "titulo": "Oficina de dança contemporânea", "data": dia, "hora": "14:00", "local": "Sede da Expressar",
            "publico_alvo": "Alunos da rede pública", "vagas": "2", "entidade": self.escola.pk})
        return r, AcaoFormativa.objects.get()

    def test_inscricao_pelo_link_com_vagas(self):
        r, acao = self.criar()
        self.assertRedirects(r, reverse("incentivo:acao", args=[acao.pk]))
        self.assertContains(self.client.get(reverse("incentivo:acoes", args=[self.e.pk])), "Meta da regra: <strong>52 pessoas")
        from incentivo import acoes as ac

        url = ac.link(acao).replace("http://localhost:8000", "")
        self.client.logout()
        self.assertContains(self.client.get(url), "2 vagas livres")
        self.assertContains(self.client.post(url, {"nome": "Bia", "email": "bia@exemplo.test"}), "Inscrição feita")
        self.assertContains(self.client.post(url, {"nome": "Bia", "email": "bia@exemplo.test"}), "já está inscrito")
        self.client.post(url, {"nome": "Caio", "email": "caio@exemplo.test"})
        self.assertContains(self.client.get(url), "As vagas acabaram")
        self.assertEqual(InscricaoAcao.objects.filter(acao=acao).count(), 2)

    def test_csv_presenca_lista_e_relatorio(self):
        _, acao = self.criar()
        AcaoFormativa.objects.filter(pk=acao.pk).update(vagas=10)
        url = reverse("incentivo:acao", args=[acao.pk])
        arquivo = SimpleUploadedFile("lista.csv", b"nome;email;escola\nDavi;davi@exemplo.test;EE Messias\nEva;;EE Messias\n;x;\n"
, content_type="text/csv")
        r = self.client.post(url, {"acao": "importar", "arquivo": arquivo})
        self.assertContains(r, "Linha 4: Informe o nome")
        self.assertEqual(acao.inscricoes.count(), 2)
        davi = acao.inscricoes.get(nome="Davi")
        self.client.post(url, {"acao": "presenca", "presente": [davi.pk]})
        davi.refresh_from_db()
        self.assertIsNotNone(davi.presente_em)
        self.assertTrue(self.client.get(url + "?baixar=lista").content.startswith(b"%PDF"))
        self.assertIn("Davi", self.client.get(url + "?baixar=csv").content.decode("utf-8-sig"))
        tela = self.client.get(reverse("incentivo:relatorio", args=[self.e.pk]))
        self.assertContains(tela, "Oficina de dança contemporânea")
        self.assertContains(tela, "1 de 2 inscritos presentes")
