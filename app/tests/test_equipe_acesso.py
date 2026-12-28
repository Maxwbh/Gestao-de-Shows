"""Abrangência pelo perfil em dois espetáculos publicados (A1): menu, lista e acesso direto pelo endereço."""
from datetime import time, timedelta

from django.urls import reverse
from django.utils import timezone

from contas.models import MembroEquipe, Perfil
from contas.permissoes import eventos_visiveis
from eventos import servicos as ev
from eventos.models import Evento, Sessao
from eventos.servicos import SessaoInformada
from portaria.models import AcessoPortaria
from tests.test_compra import Comprador
from tests.test_eventos import SP, membro


class DoisEspetaculos(Comprador):
    """A = Festival (do Comprador), B = Mostra de Inverno, os dois publicados e com venda aberta."""

    def setUp(self):
        super().setUp()
        self.b = self.evento("Mostra de Inverno")
        dia = (timezone.now() + timedelta(days=70)).astimezone(SP).date()
        assert ev.salvar_data_e_local(self.b, [SessaoInformada(dia, time(19, 0), self.sede.pk)], {self.sede.pk: 100},
                                      timezone.now()).ok
        self.sessao_b = Sessao.objects.get(evento_local__evento=self.b)
        self.ingresso(evento=self.b)
        self.imagem(evento=self.b)
        self.publicar(self.b)
        self.client.force_login(self.adm)

    def cadastrar(self, email, perfil, eventos=(), **colunas):
        """perfil pode ser um ou vários ("financeiro,portaria"); eventos vão na coluna de cada perfil operacional."""
        perfis = perfil.split(",")
        marcas = {p: [e.pk for e in eventos] for p in perfis if p in ("portaria", "bilheteria")}
        marcas |= {p: [e.pk for e in lista] for p, lista in colunas.items()}
        linhas = sorted({pk for lista in marcas.values() for pk in lista})
        r = self.client.post(reverse("configuracoes:equipe_novo"), {
            "nome": email.split("@")[0], "email": email, "perfis": perfis, "ativo": "1", "linha": linhas, **marcas})
        self.assertEqual(r.status_code, 302, r.content.decode()[:500])
        self.client.get(r.url)  # consome o aviso de "Usuário cadastrado" (cita os espetáculos)
        return MembroEquipe.objects.get(usuario__email=email).usuario


class PerfisDeSistema(DoisEspetaculos):
    def test_cada_perfil_atua_nos_dois_espetaculos_nas_suas_funcoes(self):
        paulo = self.cadastrar("paulo@expressar.test", "produtor")
        fabi = self.cadastrar("fabi@expressar.test", "financeiro")
        admin2 = self.cadastrar("bia@expressar.test", "administrador")
        for usuario in (paulo, fabi, admin2):
            self.assertEqual(set(eventos_visiveis(usuario, Evento.objects.all())), {self.e, self.b})
        self.client.force_login(paulo)
        lista = self.client.get(reverse("eventos:lista"))
        self.assertContains(lista, "Festival Expressar 2026")
        self.assertContains(lista, "Mostra de Inverno")
        for e in (self.e, self.b):
            self.assertEqual(self.client.get(reverse("eventos:participantes", args=[e.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("financeiro:conciliacao")).status_code, 403)  # só Financeiro e Administrador
        self.assertEqual(self.client.get(reverse("configuracoes:equipe")).status_code, 403)
        self.client.force_login(fabi)
        self.assertEqual(self.client.get(reverse("financeiro:conciliacao")).status_code, 200)
        self.assertEqual(self.client.get(reverse("eventos:lista")).status_code, 403)
        for e in (self.e, self.b):
            self.assertEqual(self.client.get(reverse("financeiro:recebimentos"), {"evento": e.pk}).status_code, 200)
        self.client.force_login(admin2)
        self.assertEqual(self.client.get(reverse("configuracoes:equipe")).status_code, 200)
        self.assertEqual(self.client.get(reverse("bilheteria:vender", args=[self.sessao_b.pk])).status_code, 200)


class Operadores(DoisEspetaculos):
    def test_bilheteria_so_no_espetaculo_a(self):
        caio = self.cadastrar("caio@expressar.test", "bilheteria", [self.e])
        self.client.force_login(caio)
        lista = self.client.get(reverse("bilheteria:lista"))
        self.assertContains(lista, "Festival Expressar 2026")
        self.assertNotContains(lista, "Mostra de Inverno")
        self.assertEqual(self.client.get(reverse("bilheteria:vender", args=[self.sessao.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("bilheteria:vender", args=[self.sessao_b.pk])).status_code, 404)
        r = self.client.post(reverse("bilheteria:vender", args=[self.sessao_b.pk]),
                             {f"q-{self.b.tipos_ingresso.get().pk}-1": 1, "meio": "dinheiro"})
        self.assertEqual(r.status_code, 404)
        self.assertFalse(self.sessao_b.ingressos.exists())

    def test_portaria_so_no_espetaculo_a(self):
        eva = self.cadastrar("eva@expressar.test", "portaria", [self.e])
        # O cadastro já põe a pessoa na equipe da portaria de A, com a validade de sempre (HU-176).
        acesso = AcessoPortaria.objects.get(usuario=eva)
        self.assertEqual(acesso.evento, self.e)
        self.assertGreater(acesso.valido_ate, self.sessao.inicio)
        self.client.force_login(eva)
        lista = self.client.get(reverse("portaria:lista"), follow=True)
        self.assertContains(lista, "Festival Expressar 2026")
        self.assertNotContains(lista, "Mostra de Inverno")
        self.assertEqual(self.client.get(reverse("portaria:sessao", args=[self.e.pk])).status_code, 200)
        recusa = self.client.get(reverse("portaria:sessao", args=[self.b.pk]))
        self.assertContains(recusa, "Você não está vinculado a este espetáculo", status_code=403)
        # Mesmo na equipe da portaria de B (vínculo antigo), sem o vínculo do cadastro o acesso é recusado.
        AcessoPortaria.objects.create(evento=self.b, usuario=eva, valido_ate=self.sessao_b.inicio + timedelta(days=1))
        self.assertEqual(self.client.get(reverse("portaria:sessao", args=[self.b.pk])).status_code, 403)

    def test_tirar_o_vinculo_tira_da_equipe_da_portaria(self):
        eva = self.cadastrar("eva@expressar.test", "portaria", [self.e, self.b])
        self.assertEqual(AcessoPortaria.objects.filter(usuario=eva, revogado_em__isnull=True).count(), 2)
        self.client.post(reverse("configuracoes:equipe_membro", args=[eva.membro_equipe.pk]),
                         {"acao": "salvar", "perfis": ["portaria"], "ativo": "1", "linha": [self.b.pk], "portaria": [self.b.pk]})
        ativos = AcessoPortaria.objects.filter(usuario=eva, revogado_em__isnull=True)
        self.assertEqual([a.evento for a in ativos], [self.b])

    def test_aba_portaria_do_evento_mantem_o_vinculo(self):
        eva = self.cadastrar("eva@expressar.test", "portaria", [self.b])
        r = self.client.post(reverse("eventos:portaria", args=[self.e.pk]), {"acao": "adicionar", "usuario": eva.pk})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(set(eventos_visiveis(eva, Evento.objects.all())), {self.e, self.b})
        acesso = AcessoPortaria.objects.get(usuario=eva, evento=self.e)
        self.client.post(reverse("eventos:portaria", args=[self.e.pk]), {"acao": f"revogar-{acesso.pk}"})
        self.assertEqual(list(eventos_visiveis(eva, Evento.objects.all())), [self.b])

    def test_operador_sem_vinculo_nao_ve_nada(self):
        caio = membro("caio@expressar.test", Perfil.BILHETERIA)
        self.assertFalse(eventos_visiveis(caio, Evento.objects.all()).exists())
        self.client.force_login(caio)
        self.assertNotContains(self.client.get(reverse("bilheteria:lista")), "Festival Expressar 2026")
        self.assertEqual(self.client.get(reverse("bilheteria:vender", args=[self.sessao.pk])).status_code, 404)


class PerfisSomados(DoisEspetaculos):
    """Regra de 22/12/2026: perfis cumulativos, cada um na sua abrangência."""

    def test_financeiro_no_sistema_e_portaria_so_em_a(self):
        marina = self.cadastrar("marina@expressar.test", "financeiro,portaria", [self.e])
        self.client.force_login(marina)
        for e in (self.e, self.b):  # Financeiro: os dois espetáculos
            self.assertEqual(self.client.get(reverse("financeiro:recebimentos"), {"evento": e.pk}).status_code, 200)
        self.assertEqual(self.client.get(reverse("portaria:sessao", args=[self.e.pk])).status_code, 200)
        recusa = self.client.get(reverse("portaria:sessao", args=[self.b.pk]))  # Portaria: só A, apesar do Financeiro
        self.assertContains(recusa, "Você não está vinculado a este espetáculo", status_code=403)
        lista = self.client.get(reverse("portaria:lista"), follow=True)
        self.assertContains(lista, "Festival Expressar 2026")
        self.assertNotContains(lista, "Mostra de Inverno")
        self.assertEqual(self.client.get(reverse("eventos:lista")).status_code, 403)  # nada de Produtor
        menu = self.client.get(reverse("financeiro:recebimentos")).content.decode()
        self.assertIn(reverse("portaria:lista"), menu)  # os dois menus, sem trocar de perfil

    def test_portaria_em_a_e_bilheteria_em_b(self):
        lia = self.cadastrar("lia@expressar.test", "portaria,bilheteria", portaria=[self.e], bilheteria=[self.b])
        self.client.force_login(lia)
        tela = self.client.get(reverse("bilheteria:lista")).content.decode()
        vendas = tela[tela.index('class="portaria-lista"'):]  # o menu Conta lista as funções de cada espetáculo; aqui só as sessões
        self.assertIn("Mostra de Inverno", vendas)
        self.assertNotIn("Festival Expressar 2026", vendas)
        self.assertEqual(self.client.get(reverse("bilheteria:vender", args=[self.sessao.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("bilheteria:vender", args=[self.sessao_b.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("portaria:sessao", args=[self.e.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("portaria:sessao", args=[self.b.pk])).status_code, 403)
        self.assertEqual([a.evento for a in AcessoPortaria.objects.filter(usuario=lia)], [self.e])
