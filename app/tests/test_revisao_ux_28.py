"""Revisão de UX e UI de 28/12/2026: Usuários, menu Conta, lateral em grupos e telas do evento."""
from django.urls import reverse

from contas.models import AcessoEspetaculo, MembroEquipe, Perfil
from privacidade.models import RegistroAuditoria
from tests.test_equipe import ComEquipe
from tests.test_eventos import membro
from tests.test_painel_evento import ComVendas


class Usuarios(ComEquipe):
    def test_titulo_so_com_texto(self):
        """UX-008: o bloco do título não leva a janela nem o script."""
        tela = self.client.get(reverse("configuracoes:equipe")).content.decode()
        self.assertIn("<title>Usuários — Gestão de Shows</title>", tela)
        self.assertEqual(tela.count("data-janela-dialogo"), 1)

    def test_desativar_pede_confirmacao(self):
        """UX-004: o menu leva à confirmação, com nome e funções; só o POST desativa."""
        eva = membro("eva@expressar.test", Perfil.PORTARIA)
        self.liberar(eva, self.e)
        url = reverse("configuracoes:equipe_desativar", args=[eva.membro_equipe.pk])
        lista = self.client.get(reverse("configuracoes:equipe")).content.decode()
        self.assertIn(url, lista)
        self.assertNotIn('value="suspender"', lista)
        janela = self.client.get(url, HTTP_HX_REQUEST="true").content.decode()
        self.assertNotIn("<html", janela)
        self.assertIn("Desativar eva?", janela)
        self.assertIn("Portaria em Festival Expressar 2026", janela)
        self.assertEqual(MembroEquipe.objects.get(usuario=eva).situacao, "ativo")  # abrir não muda nada
        r = self.client.post(url, {"origem": "lista"})
        self.assertRedirects(r, reverse("configuracoes:equipe"), fetch_redirect_response=False)
        self.assertEqual(MembroEquipe.objects.get(usuario=eva).situacao, "suspenso")
        self.assertTrue(RegistroAuditoria.objects.filter(acao="equipe.suspender").exists())

    def test_ultimo_admin_continua_protegido(self):
        r = self.client.post(reverse("configuracoes:equipe_desativar", args=[self.adm.membro_equipe.pk]), follow=True)
        self.assertEqual(MembroEquipe.objects.get(usuario=self.adm).situacao, "ativo")
        self.assertContains(r, "Administrador")

    def test_liberar_nas_duas_funcoes_e_escolha_preservada(self):
        """UX-002 e decisão de 28/12/2026: Portaria e Bilheteria juntas; após erro, a escolha continua marcada."""
        caio = membro("caio@expressar.test", Perfil.PORTARIA)
        MembroEquipe.objects.filter(usuario=caio).update(perfis=["portaria", "bilheteria"])
        self.liberar(caio, self.e)
        mostra = self.evento("Mostra de Inverno")
        url = reverse("configuracoes:equipe_liberar", args=[caio.membro_equipe.pk])
        janela = self.client.get(url, HTTP_HX_REQUEST="true").content.decode()
        self.assertIn('type="checkbox" name="perfil" value="portaria" >', janela)  # nada pré-marcado
        self.assertIn('type="checkbox" name="perfil" value="bilheteria" >', janela)
        r = self.client.post(url, {"evento": mostra.pk})
        self.assertContains(r, "Escolha a função neste espetáculo", status_code=422)
        r = self.client.post(url, {"perfil": "bilheteria"})
        self.assertContains(r, "Escolha o espetáculo", status_code=422)
        self.assertContains(r, 'value="bilheteria" checked', status_code=422)
        self.assertNotContains(r, 'value="portaria" checked', status_code=422)
        r = self.client.post(url, {"evento": mostra.pk, "perfil": ["portaria", "bilheteria"]}, follow=True)
        self.assertContains(r, "Mostra de Inverno liberado para caio na Portaria e Bilheteria.")
        self.assertEqual(self.acessos(caio), [("bilheteria", "Mostra de Inverno"), ("portaria", "Festival Expressar 2026"),
                                              ("portaria", "Mostra de Inverno")])
        # Uma já existe: libera a que falta, sem erro.
        r = self.client.post(url, {"evento": self.e.pk, "perfil": ["portaria", "bilheteria"]}, follow=True)
        self.assertContains(r, "Festival Expressar 2026 liberado para caio na Bilheteria.")
        self.assertEqual(AcessoEspetaculo.objects.filter(membro__usuario=caio).count(), 4)
        # As duas já existem: erro, sem duplicar.
        r = self.client.post(url, {"evento": self.e.pk, "perfil": ["portaria", "bilheteria"]})
        self.assertContains(r, "já tem Festival Expressar 2026", status_code=422)

    def test_menu_de_acoes_com_fechar(self):
        eva = membro("eva@expressar.test", Perfil.PORTARIA)
        self.liberar(eva, self.e)
        self.assertContains(self.client.get(reverse("configuracoes:equipe")), "data-fechar-menu")


class MenuConta(ComEquipe):
    def test_funcoes_somadas_e_troca_de_area(self):
        """UX-003 e UX-019: quem soma Financeiro e Portaria vê as funções e passa de uma área à outra."""
        marina = membro("marina@expressar.test", Perfil.FINANCEIRO)
        MembroEquipe.objects.filter(usuario=marina).update(perfis=["financeiro", "portaria"])
        self.liberar(marina, self.e)
        self.client.force_login(marina)
        portaria = self.client.get(reverse("portaria:lista")).content.decode()
        self.assertIn("Minhas funções", portaria)
        self.assertIn("Financeiro (todos os espetáculos) · Portaria em Festival Expressar 2026", portaria)
        self.assertIn("Trocar área", portaria)
        self.assertIn(f'href="{reverse("financeiro:recebimentos")}">Painel da produtora', portaria)
        painel = self.client.get(reverse("financeiro:recebimentos")).content.decode()
        self.assertIn(f'href="{reverse("portaria:lista")}">Portaria', painel)
        self.assertNotIn(f'href="{reverse("bilheteria:lista")}"', painel)  # só o que a pessoa pode

    def test_so_portaria_nao_ve_painel(self):
        eva = membro("eva@expressar.test", Perfil.PORTARIA)
        self.liberar(eva, self.e)
        self.client.force_login(eva)
        tela = self.client.get(reverse("portaria:lista")).content.decode()
        self.assertNotIn("Trocar área", tela)
        self.assertIn("Sair", tela)

    def test_comprador_com_meus_kits_na_conta(self):
        """UX-018: Meus kits e Sair no menu da conta; sem funções nem áreas da equipe."""
        from contas.models import Usuario

        maria = Usuario.objects.create_user("maria@exemplo.test", "senha-forte-123", nome="Maria")
        self.client.force_login(maria)
        tela = self.client.get(reverse("inicio")).content.decode()
        self.assertIn("data-menu-conta", tela)
        self.assertIn("Meus kits", tela)
        self.assertNotIn("Minhas funções", tela)
        self.assertNotIn("Trocar área", tela)

    def test_lateral_em_grupos_com_usuarios_primeiro(self):
        """UX-005: Administração começa por Usuários; os grupos são recolhíveis."""
        tela = self.client.get(reverse("configuracoes:equipe")).content.decode()
        # R4: Atendimento virou acesso direto e a Administração, dois grupos (Produtora e equipe; Vendas e recebimento).
        for grupo in ("eventos", "operacao", "financeiro", "cadastros", "produtora", "vendas"):
            self.assertIn(f'data-menu-grupo="{grupo}"', tela)
        adm = tela[tela.index('data-menu-grupo="produtora"'):]
        self.assertLess(adm.index(">Usuários<"), adm.index(">Produtora<"))
        self.assertIn("data-menu-recolher", tela)

    def test_assistente_volta_a_eventos(self):
        """UX-007: o link do assistente volta à lista; Sair fica no menu da conta."""
        tela = self.client.get(reverse("eventos:basico", args=[self.e.pk])).content.decode()
        self.assertIn("Voltar a eventos</a>", tela)
        self.assertNotIn("‹", tela)  # chevron-left no lugar da seta de texto (30/12/2026)
        self.assertNotIn("Sair para Meus eventos", tela)
        self.assertIn("data-menu-conta", tela)


class TelasDoEvento(ComVendas):
    def test_topo_com_secoes_e_mais_acoes_em_grupos(self):
        """UX-006, UX-012 e UX-015."""
        tela = self.abrir().content.decode()
        self.assertIn("data-secoes-evento", tela)
        self.assertIn("Equipe e entradas", tela)
        self.assertIn('<summary class="botao">Configurar evento</summary>', tela)  # R4: menu próprio
        self.assertIn('<p class="mais-acoes-grupo">Divulgar e reutilizar</p>', tela)
        self.assertLess(tela.index("Salvar como modelo"), tela.index("Cancelar evento"))

    def test_equipe_e_entradas_com_operar_portaria_no_topo(self):
        self.client.force_login(self.adm)
        tela = self.client.get(reverse("eventos:portaria", args=[self.e.pk])).content.decode()
        self.assertIn("<title>Equipe e entradas", tela)
        self.assertLess(tela.index("Operar portaria"), tela.index("Equipe da portaria neste evento"))

    def test_atalhos_do_financeiro_dizem_o_escopo(self):
        """UX-011: Reembolsos, Participantes e Borderô abrem o evento inteiro, e a tela diz isso."""
        self.client.force_login(self.adm)
        url = reverse("financeiro:recebimentos")
        self.assertContains(self.client.get(url, {"evento": self.e.pk}), "Ver também, do evento inteiro:")
        self.assertContains(self.client.get(url, {"evento": self.e.pk, "de": "01/12/2026", "ate": "20/12/2026"}),
                            "(sem o período escolhido)")

    def test_kit_com_revisar_kit_e_barra(self):
        """UX-009: o botão diz o que faz e a barra do celular repete preço e revisão."""
        self.client.force_login(self.adm)
        tela = self.client.get(reverse("eventos:kit_novo", args=[self.e.pk])).content.decode()
        self.assertEqual(tela.count(">Revisar kit</button>"), 2)
        self.assertIn('class="kit-barra"', tela)
        self.assertNotIn("Revisar e salvar", tela)
