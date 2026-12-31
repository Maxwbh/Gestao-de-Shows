"""Usuários da equipe (HU-004, HU-005): cadastro direto pelo Administrador e abrangência pelo perfil (A1, A2)."""
import re
from io import StringIO
from unittest import mock

from django.contrib.auth import SESSION_KEY
from django.core import mail
from django.core.management import call_command
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from contas import equipe
from contas.models import AcessoEspetaculo, ConviteEquipe, MembroEquipe, Perfil, Usuario
from contas.permissoes import eventos_visiveis, perfil_de, perfis_de
from eventos.models import Evento
from privacidade.models import RegistroAuditoria
from tests.test_eventos import Base, membro

SENHA = "senha-forte-123"


@override_settings(SITE_URL="http://testserver")
class ComEquipe(Base):
    def setUp(self):
        self.e = self.evento()
        self.client.force_login(self.adm)

    def cadastrar(self, **extra):
        dados = {"nome": "Eva Martins", "email": "Eva@Expressar.test", "perfis": ["portaria"], "ativo": "1",
                 "linha": [self.e.pk], "portaria": [self.e.pk]}
        return self.client.post(reverse("configuracoes:equipe_novo"), dados | extra)

    def ficha(self, usuario):
        return reverse("configuracoes:equipe_membro", args=[usuario.membro_equipe.pk])

    def salvar(self, usuario, **dados):
        return self.client.post(self.ficha(usuario), {"acao": "salvar", "ativo": "1"} | dados)

    def liberar(self, usuario, evento, perfil=Perfil.PORTARIA):
        return AcessoEspetaculo.objects.create(membro=usuario.membro_equipe, evento=evento, perfil=perfil)

    def acessos(self, usuario):
        return sorted((a.perfil, a.evento.nome) for a in AcessoEspetaculo.objects.filter(membro__usuario=usuario))

    def link(self, indice=-1):
        return re.search(r"http://testserver(/acesso/\S+/)", mail.outbox[indice].body).group(1)


class CadastroDireto(ComEquipe):
    def test_perfis_de_sistema_salvam_sem_escolher_espetaculo(self):
        for i, perfil in enumerate(("administrador", "produtor", "financeiro")):
            r = self.cadastrar(email=f"p{i}@expressar.test", perfis=[perfil], linha=[], portaria=[])
            self.assertRedirects(r, reverse("configuracoes:equipe"), fetch_redirect_response=False)
            m = MembroEquipe.objects.get(usuario__email=f"p{i}@expressar.test")
            self.assertEqual((m.perfis, m.situacao, m.acessos.count()), ([perfil], "ativo", 0))
            self.assertIn("Usuário cadastrado", self.client.get(reverse("configuracoes:equipe")).content.decode())

    def test_varios_perfis_e_permissoes_por_espetaculo(self):
        mostra = self.evento("Mostra de Inverno")
        r = self.cadastrar(perfis=["portaria", "financeiro", "bilheteria"], linha=[self.e.pk, mostra.pk],
                           portaria=[self.e.pk, mostra.pk], bilheteria=[mostra.pk], telefone="31999998888")
        self.assertEqual(r.status_code, 302)
        m = MembroEquipe.objects.get(usuario__email="eva@expressar.test")
        self.assertEqual((m.perfis, m.telefone), (["financeiro", "portaria", "bilheteria"], "(31) 99999-8888"))
        self.assertEqual(self.acessos(m.usuario), [("bilheteria", "Mostra de Inverno"), ("portaria", "Festival Expressar 2026"),
                                                   ("portaria", "Mostra de Inverno")])
        self.assertEqual(perfis_de(m.usuario), {Perfil.FINANCEIRO, Perfil.PORTARIA, Perfil.BILHETERIA})
        self.assertEqual(perfil_de(m.usuario), Perfil.FINANCEIRO)  # tela inicial do perfil mais amplo
        auditoria = RegistroAuditoria.objects.get(acao="equipe.cadastrar")
        self.assertEqual(auditoria.depois["acessos"], {"bilheteria": ["Mostra de Inverno"],
                                                       "portaria": ["Festival Expressar 2026", "Mostra de Inverno"]})
        self.assertNotIn("99999", str(auditoria.depois))  # telefone fora da auditoria

    def test_marcas_de_perfil_nao_escolhido_sao_descartadas(self):
        self.cadastrar(email="paulo@expressar.test", perfis=["produtor"], bilheteria=[self.e.pk])
        self.assertEqual(self.acessos(Usuario.objects.get(email="paulo@expressar.test")), [])

    def test_perfil_operacional_exige_espetaculo_na_sua_coluna(self):
        r = self.cadastrar(perfis=["portaria", "bilheteria"])  # só a coluna Portaria marcada
        self.assertContains(r, "Marque pelo menos um espetáculo na coluna Bilheteria")
        self.assertContains(r, 'href="#acessos"')
        self.assertFalse(Usuario.objects.filter(email="eva@expressar.test").exists())
        self.assertContains(self.cadastrar(perfis=[]), "Escolha pelo menos um perfil")
        r = self.cadastrar(perfis=["bilheteria"], bilheteria=[self.e.pk])
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.acessos(Usuario.objects.get(email="eva@expressar.test")), [("bilheteria", "Festival Expressar 2026")])

    def test_adicionar_e_remover_sem_javascript_so_redesenham(self):
        mostra = self.evento("Mostra de Inverno")
        r = self.cadastrar(linha=[self.e.pk], acao="adicionar", novo_evento=mostra.pk)
        self.assertEqual(r.status_code, 200)
        tela = r.content.decode()
        self.assertIn(f'name="portaria" value="{mostra.pk}" aria-label="Portaria em Mostra de Inverno" checked', tela)
        self.assertFalse(Usuario.objects.filter(email="eva@expressar.test").exists())
        r = self.cadastrar(linha=[self.e.pk, mostra.pk], remover=self.e.pk)
        self.assertNotIn(f'name="linha" value="{self.e.pk}"', r.content.decode())
        self.assertFalse(Usuario.objects.filter(email="eva@expressar.test").exists())

    def test_telefone_invalido_e_inativo(self):
        self.assertContains(self.cadastrar(telefone="123"), "Informe DDD e número")
        r = self.cadastrar(ativo="", perfis=["financeiro"])
        self.assertEqual(r.status_code, 302)
        m = MembroEquipe.objects.get(usuario__email="eva@expressar.test")
        self.assertEqual(m.situacao, "suspenso")
        self.assertEqual(len(mail.outbox), 0)  # inativo não recebe o link agora
        self.assertEqual(perfis_de(m.usuario), set())

    def test_formulario(self):
        tela = self.client.get(reverse("configuracoes:equipe_novo")).content.decode()
        for texto in ("Novo usuário", "Salvar usuário", "Dados pessoais", "Telefone", 'role="switch"', "Perfis de acesso *",
                      'name="perfis" multiple data-combobox', "Permissões por espetáculo", "Pesquisar e selecionar espetáculo",
                      "Adicionar", "Configura o sistema e gerencia usuários e recebimentos", "Cancelar"):
            self.assertIn(texto, tela)
        for texto in ("Todos os eventos", 'name="todos"', "convite", "Convidar", 'type="radio" name="perfil"'):
            self.assertNotIn(texto, tela)
        self.assertNotIn("selected>", tela)  # começa sem perfil escolhido

    def test_cadastro_nao_depende_do_email(self):
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("servidor fora")):
            r = self.cadastrar(perfis=["financeiro"])
        self.assertEqual(r.status_code, 302)
        m = MembroEquipe.objects.get(usuario__email="eva@expressar.test")
        self.assertEqual(m.situacao, "ativo")
        tela = self.client.get(reverse("configuracoes:equipe")).content.decode()
        self.assertIn("Usuário cadastrado", tela)
        self.assertIn("O e-mail com o link para criar a senha não saiu", tela)

    def test_primeiro_acesso_pelo_link_cria_a_senha(self):
        self.cadastrar()
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("criar a sua senha", mail.outbox[0].body)
        self.assertNotIn("convite", mail.outbox[0].body.lower())
        u = Usuario.objects.get(email="eva@expressar.test")
        self.assertFalse(self.client.login(username="eva@expressar.test", password=SENHA))
        self.client.logout()
        tela = self.client.get(self.link(), follow=True)
        self.assertContains(tela, "Criar a sua senha")
        r = self.client.post(tela.redirect_chain[-1][0], {"new_password1": SENHA, "new_password2": SENHA})
        self.assertRedirects(r, reverse("password_reset_complete"), fetch_redirect_response=False)
        u.refresh_from_db()
        self.assertTrue(u.check_password(SENHA))
        self.assertIsNotNone(u.email_confirmado_em)
        self.assertContains(self.client.get(self.link(), follow=True), "Este link expirou ou já foi usado")

    def test_conta_de_comprador_exige_confirmacao_e_preserva_tudo(self):
        maria = Usuario.objects.create_user("maria@exemplo.test", SENHA, nome="Maria Souza", cpf="52998224725")
        r = self.cadastrar(nome="Outro Nome", email="maria@exemplo.test", perfis=["financeiro"])
        self.assertContains(r, "Já existe uma conta com maria@exemplo.test")
        self.assertContains(r, "Associar acessos à conta")
        self.assertFalse(MembroEquipe.objects.filter(usuario=maria).exists())
        r = self.cadastrar(nome="Outro Nome", email="maria@exemplo.test", perfis=["financeiro"], associar="1")
        self.assertEqual(r.status_code, 302)
        maria.refresh_from_db()
        self.assertEqual((maria.nome, maria.cpf), ("Maria Souza", "52998224725"))
        self.assertTrue(maria.check_password(SENHA))
        self.assertEqual(perfil_de(maria), Perfil.FINANCEIRO)
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(RegistroAuditoria.objects.get(acao="equipe.cadastrar").depois["conta"], "existente")

    def test_email_de_quem_ja_e_da_equipe_leva_a_ficha(self):
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        r = self.cadastrar(email="PAULO@expressar.test", perfis=["financeiro"])
        self.assertContains(r, "Esta pessoa já é usuária da equipe")
        self.assertContains(r, self.ficha(paulo))
        self.assertEqual(MembroEquipe.objects.get(usuario=paulo).perfis, ["produtor"])  # sem mudança silenciosa

    def test_erro_preserva_dados_e_resume(self):
        tela = self.cadastrar(nome="", portaria=[]).content.decode()
        self.assertIn('class="resumo-erros"', tela)
        self.assertIn('href="#nome"', tela)
        self.assertIn('value="portaria" data-sistema="0"', tela)
        self.assertRegex(tela, r'value="portaria" data-sistema="0" data-descricao="[^"]+" selected')
        self.assertIn('value="eva@expressar.test"', tela)

    def test_resumo(self):
        P = Perfil
        self.assertEqual(equipe.resumo("Eva", ["portaria"], {P.PORTARIA: [self.e]}), "Eva · Portaria em Festival Expressar 2026")
        self.assertEqual(equipe.resumo("Eva", ["financeiro"], {}), "Eva · Financeiro (todos os espetáculos)")
        self.assertEqual(equipe.resumo("Eva", ["bilheteria"], {}), "Eva · Bilheteria: selecione os espetáculos")
        varios = [self.evento(f"Mostra {i}") for i in range(4)]
        self.assertEqual(equipe.resumo("Eva", ["portaria", "financeiro"], {P.PORTARIA: varios}),
                         "Eva · Financeiro (todos os espetáculos) · Portaria em 4 espetáculos")
        self.assertEqual(equipe.alcance(["financeiro", "portaria"], {P.PORTARIA: varios[:3]}), "Sistema · 3 espetáculos na Portaria")
        self.assertEqual(equipe.alcance(["bilheteria"], {P.BILHETERIA: varios[:2]}), "2 espetáculos")
        self.assertEqual(equipe.alcance(["administrador"], {}), "Sistema")

    def test_so_o_administrador(self):
        self.client.force_login(membro("paulo@expressar.test", Perfil.PRODUTOR))
        self.assertEqual(self.client.get(reverse("configuracoes:equipe_novo")).status_code, 403)
        self.assertEqual(self.cadastrar().status_code, 403)


class ConvitesAntigos(ComEquipe):
    def convite(self):
        return ConviteEquipe.objects.create(nome="Carla", email="carla@expressar.test", perfil=Perfil.PRODUTOR,
                                            token_hash="x" * 64, convidado_por=self.adm,
                                            expira_em=timezone.now() + timezone.timedelta(days=7))

    def test_link_antigo_nao_concede_acesso(self):
        self.convite()
        self.client.logout()
        for metodo in (self.client.get, self.client.post):
            r = metodo("/convite/qualquer-token/")
            self.assertContains(r, "Este link de convite não vale mais", status_code=410)
        self.assertFalse(MembroEquipe.objects.filter(usuario__email="carla@expressar.test").exists())

    def test_enderecos_antigos_levam_ao_cadastro(self):
        self.assertRedirects(self.client.get(reverse("configuracoes:equipe_convidar")), reverse("configuracoes:equipe_novo"))
        c = self.convite()
        r = self.client.post(reverse("configuracoes:equipe_convite", args=[c.pk]), {"acao": "reenviar"})
        self.assertRedirects(r, reverse("configuracoes:equipe"), fetch_redirect_response=False)
        c.refresh_from_db()
        self.assertEqual((c.situacao, c.reenviado_em), ("pendente", None))
        self.assertEqual(len(mail.outbox), 0)
        self.assertNotContains(self.client.get(reverse("configuracoes:equipe")), "carla@expressar.test")


class Lista(ComEquipe):
    def test_colunas_filtros_e_menu(self):
        membro("paulo@expressar.test", Perfil.PRODUTOR)
        membro("fabi@expressar.test", Perfil.FINANCEIRO, situacao="suspenso")
        eva = membro("eva@expressar.test", Perfil.PORTARIA)
        self.liberar(eva, self.e)
        bruno = membro("bruno@expressar.test", Perfil.BILHETERIA)
        self.liberar(bruno, self.e, Perfil.BILHETERIA)
        self.liberar(bruno, self.evento("Mostra de Inverno"), Perfil.BILHETERIA)
        marina = membro("marina@expressar.test", Perfil.FINANCEIRO)
        MembroEquipe.objects.filter(usuario=marina).update(perfis=["financeiro", "portaria"])
        self.liberar(marina, self.e)
        membro("caio@expressar.test", Perfil.BILHETERIA)
        url = reverse("configuracoes:equipe")
        tela = self.client.get(url).content.decode()
        for texto in ("Usuários", "Novo usuário", "Usuário", "Perfis", "Espetáculos autorizados", "Situação", "Sistema",
                      "Financeiro · Portaria", "Sistema · 1 espetáculo na Portaria", "1 espetáculo", "2 espetáculos",
                      "Mostra de Inverno", "Nenhum espetáculo na Bilheteria", "sem espetáculo válido", "Inativo", "Nunca entrou",
                      "(você)", "Editar usuário", "Gerenciar acessos", "Liberar espetáculo", "Redefinir senha",
                      "Desativar usuário", "Reativar usuário", "Consultar histórico"):
            self.assertIn(texto, tela)
        for texto in ("Convidar", "Reenviar", "Convidado", "Convite"):
            self.assertNotIn(texto, tela)
        self.assertContains(self.client.get(url, {"perfil": "portaria"}), "marina@expressar.test")  # qualquer dos perfis
        self.assertNotContains(self.client.get(url, {"perfil": "produtor"}), "fabi@expressar.test")
        self.assertNotContains(self.client.get(url, {"situacao": "suspenso"}), "paulo@expressar.test")
        self.assertContains(self.client.get(url, {"q": "EVA"}), "eva@expressar.test")

    def test_acoes_rapidas_voltam_para_a_lista(self):
        eva = membro("eva@expressar.test", Perfil.PORTARIA)
        self.liberar(eva, self.e)
        r = self.client.post(self.ficha(eva), {"acao": "suspender", "origem": "lista"})
        self.assertRedirects(r, reverse("configuracoes:equipe"), fetch_redirect_response=False)
        self.assertEqual(MembroEquipe.objects.get(usuario=eva).situacao, "suspenso")
        self.client.post(self.ficha(eva), {"acao": "reativar", "origem": "lista"})
        self.assertEqual(MembroEquipe.objects.get(usuario=eva).situacao, "ativo")
        eva.last_login = timezone.now()
        eva.save()
        self.client.post(self.ficha(eva), {"acao": "redefinir_senha", "origem": "lista"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/senha/", mail.outbox[0].body)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="equipe.redefinir_senha").exists())

    def test_liberar_espetaculo_sem_mexer_no_resto(self):
        eva = membro("eva@expressar.test", Perfil.PORTARIA)
        self.liberar(eva, self.e)
        mostra = self.evento("Mostra de Inverno")
        url = reverse("configuracoes:equipe_liberar", args=[eva.membro_equipe.pk])
        janela = self.client.get(url, HTTP_HX_REQUEST="true").content.decode()
        self.assertNotIn("<html", janela)  # só o trecho da janela
        self.assertIn("Liberar espetáculo", janela)
        self.assertIn("Função: <strong>Portaria</strong>", janela)
        r = self.client.post(url, {"evento": mostra.pk})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.acessos(eva), [("portaria", "Festival Expressar 2026"), ("portaria", "Mostra de Inverno")])
        self.assertContains(self.client.post(url, {"evento": mostra.pk}), "já tem Mostra de Inverno", status_code=422)
        self.assertEqual(AcessoEspetaculo.objects.filter(membro__usuario=eva).count(), 2)  # sem duplicar
        self.assertContains(self.client.post(url, {"evento": mostra.pk, "perfil": "bilheteria"}),
                            "Escolha Portaria ou Bilheteria entre os perfis", status_code=422)
        self.assertTrue(RegistroAuditoria.objects.filter(acao="equipe.liberar_espetaculo").exists())
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        self.assertContains(self.client.get(reverse("configuracoes:equipe_liberar", args=[paulo.membro_equipe.pk])),
                            "não tem Portaria nem Bilheteria")

    def test_salvar_volta_para_a_busca_e_destaca_a_pessoa(self):
        eva = membro("eva@expressar.test", Perfil.PORTARIA)
        self.liberar(eva, self.e)
        self.client.get(reverse("configuracoes:equipe"), {"perfil": "portaria"})
        r = self.salvar(eva, perfis=["portaria"], linha=[self.e.pk], portaria=[self.e.pk])
        self.assertRedirects(r, reverse("configuracoes:equipe") + "?perfil=portaria", fetch_redirect_response=False)
        self.assertContains(self.client.get(r.url), "linha-destaque")
        self.salvar(eva, perfis=["financeiro"])
        self.assertContains(self.client.get(reverse("configuracoes:equipe") + "?perfil=portaria"),
                            "agora não aparece com estes filtros")


class Edicao(ComEquipe):
    def setUp(self):
        super().setUp()
        self.eva = membro("eva@expressar.test", Perfil.PORTARIA)
        self.liberar(self.eva, self.e)

    def test_desmarcar_o_ultimo_espetaculo_mantem_as_permissoes(self):
        r = self.salvar(self.eva, perfis=["portaria"], linha=[self.e.pk])
        self.assertContains(r, "Marque pelo menos um espetáculo na coluna Portaria")
        m = MembroEquipe.objects.get(usuario=self.eva)
        self.assertEqual((m.perfis, self.acessos(self.eva)), (["portaria"], [("portaria", "Festival Expressar 2026")]))
        self.assertFalse(RegistroAuditoria.objects.filter(acao="equipe.alterar").exists())
        self.assertEqual(list(eventos_visiveis(self.eva, Evento.objects.all())), [self.e])  # nunca vira liberação geral

    def test_somar_e_retirar_perfis(self):
        outro = self.evento("Mostra de Inverno")
        r = self.salvar(self.eva, perfis=["portaria", "financeiro"], linha=[self.e.pk], portaria=[self.e.pk])
        self.assertEqual(r.status_code, 302)
        self.assertIn("Perfil adicionado: Financeiro", self.client.get(r.url).content.decode())
        self.assertEqual(set(eventos_visiveis(self.eva, Evento.objects.all())), {self.e, outro})  # Financeiro: sistema
        self.assertEqual(list(eventos_visiveis(self.eva, Evento.objects.all(), "checkin")), [self.e])  # Portaria: só o liberado
        self.client.force_login(self.eva)
        self.assertEqual(self.client.get(reverse("financeiro:recebimentos")).status_code, 200)
        self.client.force_login(self.adm)
        r = self.salvar(self.eva, perfis=["financeiro"], linha=[self.e.pk], portaria=[self.e.pk])
        self.assertIn("Perfil retirado: Portaria. 1 permissão por espetáculo revogada", self.client.get(r.url).content.decode())
        self.assertEqual(self.acessos(self.eva), [])  # a permissão do perfil retirado sai junto
        alteracoes = RegistroAuditoria.objects.filter(acao="equipe.alterar").order_by("pk")
        self.assertEqual(alteracoes.last().depois["revogadas"], [["portaria", "Festival Expressar 2026"]])
        self.assertEqual(alteracoes.last().antes["perfis"], ["financeiro", "portaria"])

    def test_nova_permissao_nao_refaz_as_existentes(self):
        outro = self.evento("Mostra de Inverno")
        antes = AcessoEspetaculo.objects.get(membro__usuario=self.eva)
        self.salvar(self.eva, perfis=["portaria"], linha=[self.e.pk, outro.pk], portaria=[self.e.pk, outro.pk])
        self.assertTrue(AcessoEspetaculo.objects.filter(pk=antes.pk).exists())
        registro = RegistroAuditoria.objects.get(acao="equipe.alterar")
        self.assertEqual((registro.depois["concedidas"], registro.depois["revogadas"]), ([["portaria", "Mostra de Inverno"]], []))

    def test_ficha(self):
        tela = self.client.get(self.ficha(self.eva)).content.decode()
        for texto in ("Salvar alterações", 'role="switch"', "Histórico", "Enviar link de primeiro acesso", 'id="historico"',
                      "Acesso salvo: Portaria em Festival Expressar 2026", "Dados pessoais", "Permissões por espetáculo",
                      f'name="portaria" value="{self.e.pk}" aria-label="Portaria em Festival Expressar 2026" checked'):
            self.assertIn(texto, tela)

    def test_enviar_link_de_primeiro_acesso(self):
        r = self.client.post(self.ficha(self.eva), {"acao": "primeiro_acesso"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/acesso/", mail.outbox[0].body)

    def test_situacao_pelo_switch_e_reativar_sem_espetaculo_valido(self):
        self.salvar(self.eva, ativo="", perfis=["portaria"], linha=[self.e.pk], portaria=[self.e.pk])
        self.assertEqual(perfis_de(self.eva), set())
        self.assertTrue(RegistroAuditoria.objects.filter(acao="equipe.suspender").exists())  # histórico preservado
        Evento.objects.filter(pk=self.e.pk).update(status=Evento.Status.CANCELADO)
        tela = self.client.get(self.ficha(self.eva)).content.decode()
        self.assertIn("Sem espetáculo válido na Portaria", tela)
        self.assertIn("Permissão salva em espetáculo cancelado: Festival Expressar 2026", tela)
        r = self.client.post(self.ficha(self.eva), {"acao": "reativar"}, follow=True)
        self.assertContains(r, "Sem espetáculo válido na Portaria ou na Bilheteria")
        self.assertEqual(MembroEquipe.objects.get(usuario=self.eva).situacao, "suspenso")
        outro = self.evento("Mostra de Inverno")
        self.salvar(self.eva, perfis=["portaria"], linha=[outro.pk], portaria=[outro.pk])
        self.assertEqual((perfil_de(self.eva), list(eventos_visiveis(self.eva, Evento.objects.all()))), (Perfil.PORTARIA, [outro]))

    def test_sempre_fica_um_administrador_ativo(self):
        r = self.client.post(self.ficha(self.adm), {"acao": "suspender"}, follow=True)
        self.assertContains(r, "É o único Administrador ativo")
        self.assertContains(self.salvar(self.adm, perfis=["produtor"]), "É o único Administrador ativo")
        self.assertEqual(perfil_de(self.adm), Perfil.ADMINISTRADOR)
        r = self.salvar(self.adm, perfis=["administrador", "financeiro"])  # somar perfis é permitido
        self.assertEqual(r.status_code, 302)
        self.assertEqual(MembroEquipe.objects.get(usuario=self.adm).perfis, ["administrador", "financeiro"])

    def test_ultimo_acesso_ao_entrar(self):
        self.client.logout()
        self.client.post(reverse("login"), {"username": "eva@expressar.test", "password": SENHA})
        self.assertIn(SESSION_KEY, self.client.session)
        self.assertIsNotNone(MembroEquipe.objects.get(usuario=self.eva).ultimo_acesso_em)


class Revisao(ComEquipe):
    def test_lista_e_aplica_a_regra_nos_cadastros_antigos(self):
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        self.liberar(paulo, self.e)  # permissão de Portaria sem o perfil
        membro("caio@expressar.test", Perfil.BILHETERIA, situacao="suspenso")
        ConviteEquipe.objects.create(nome="Carla", email="carla@expressar.test", perfil=Perfil.PRODUTOR, token_hash="y" * 64,
                                     convidado_por=self.adm, expira_em=timezone.now() + timezone.timedelta(days=3))
        saida = StringIO()
        call_command("revisar_equipe", stdout=saida)
        texto = saida.getvalue()
        self.assertIn("nada foi alterado", texto)
        self.assertIn("paulo@expressar.test (Produtor): saem as permissões sem o perfil", texto)
        self.assertIn("caio@expressar.test (Bilheteria) (suspenso): sem espetáculo válido na Bilheteria", texto)
        self.assertIn("Convite pendente para carla@expressar.test", texto)
        self.assertTrue(paulo.membro_equipe.acessos.exists())
        call_command("revisar_equipe", "--aplicar", stdout=StringIO())
        self.assertFalse(paulo.membro_equipe.acessos.exists())
        self.assertEqual(ConviteEquipe.objects.get().situacao, "cancelado")
        self.assertEqual(MembroEquipe.objects.get(usuario__email="caio@expressar.test").situacao, "suspenso")
        self.assertTrue(RegistroAuditoria.objects.filter(acao="equipe.revisar_abrangencia").exists())
        self.assertTrue(RegistroAuditoria.objects.filter(acao="equipe.encerrar_convite").exists())
