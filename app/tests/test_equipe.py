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
from contas.models import ConviteEquipe, MembroEquipe, Perfil, Usuario
from contas.permissoes import eventos_visiveis, perfil_de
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
        dados = {"nome": "Eva Martins", "email": "Eva@Expressar.test", "perfil": "portaria", "eventos": [self.e.pk]}
        return self.client.post(reverse("configuracoes:equipe_novo"), dados | extra)

    def ficha(self, usuario):
        return reverse("configuracoes:equipe_membro", args=[usuario.membro_equipe.pk])

    def salvar(self, usuario, **dados):
        return self.client.post(self.ficha(usuario), {"acao": "salvar"} | dados)

    def link(self, indice=-1):
        return re.search(r"http://testserver(/acesso/\S+/)", mail.outbox[indice].body).group(1)


class CadastroDireto(ComEquipe):
    def test_perfis_de_sistema_salvam_sem_escolher_espetaculo(self):
        for i, perfil in enumerate(("administrador", "produtor", "financeiro")):
            r = self.cadastrar(email=f"p{i}@expressar.test", perfil=perfil, eventos=[])
            self.assertRedirects(r, reverse("configuracoes:equipe"), fetch_redirect_response=False)
            m = MembroEquipe.objects.get(usuario__email=f"p{i}@expressar.test")
            self.assertEqual((m.perfil, m.situacao, m.eventos_permitidos.count()), (perfil, "ativo", 0))
            self.assertIn("Usuário cadastrado", self.client.get(reverse("configuracoes:equipe")).content.decode())

    def test_vinculos_enviados_para_perfil_de_sistema_sao_descartados(self):
        self.cadastrar(email="paulo@expressar.test", perfil="produtor", eventos=[self.e.pk])
        m = MembroEquipe.objects.get(usuario__email="paulo@expressar.test")
        self.assertFalse(m.eventos_permitidos.exists())
        auditoria = RegistroAuditoria.objects.get(acao="equipe.cadastrar")
        self.assertEqual((auditoria.depois["abrangencia"], auditoria.depois["eventos"]), ("sistema", []))

    def test_operador_exige_espetaculo(self):
        for perfil in ("portaria", "bilheteria"):
            r = self.cadastrar(perfil=perfil, eventos=[])
            self.assertContains(r, "Selecione pelo menos um espetáculo.")
            self.assertContains(r, 'href="#eventos-campo"')
        self.assertFalse(MembroEquipe.objects.filter(usuario__email="eva@expressar.test").exists())
        self.assertFalse(Usuario.objects.filter(email="eva@expressar.test").exists())
        r = self.cadastrar(perfil="bilheteria")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(list(MembroEquipe.objects.get(usuario__email="eva@expressar.test").eventos_permitidos.all()), [self.e])

    def test_formulario_sem_convite_e_sem_todos_os_eventos(self):
        tela = self.client.get(reverse("configuracoes:equipe_novo")).content.decode()
        for texto in ("Novo usuário", "Salvar usuário", "Espetáculos autorizados", "Dados pessoais", "Perfil de acesso",
                      "Todos os espetáculos", "Só espetáculos autorizados", "Configura o sistema e gerencia usuários e recebimentos",
                      "Gerencia eventos, ingressos, kits e cupons", "Confere pedidos, pagamentos e reembolsos"):
            self.assertIn(texto, tela)
        for texto in ("Todos os eventos", 'name="todos"', "convite", "Convidar"):
            self.assertNotIn(texto, tela)
        self.assertNotIn("checked>", tela)  # começa sem perfil nem espetáculo escolhido

    def test_cadastro_nao_depende_do_email(self):
        with mock.patch("kits.servicos.EmailMessage.send", side_effect=OSError("servidor fora")):
            r = self.cadastrar(perfil="financeiro", eventos=[])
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
        r = self.cadastrar(nome="Outro Nome", email="maria@exemplo.test", perfil="financeiro", eventos=[])
        self.assertContains(r, "Já existe uma conta com maria@exemplo.test")
        self.assertContains(r, "Associar perfil à conta")
        self.assertFalse(MembroEquipe.objects.filter(usuario=maria).exists())
        r = self.cadastrar(nome="Outro Nome", email="maria@exemplo.test", perfil="financeiro", eventos=[], associar="1")
        self.assertEqual(r.status_code, 302)
        maria.refresh_from_db()
        self.assertEqual((maria.nome, maria.cpf), ("Maria Souza", "52998224725"))
        self.assertTrue(maria.check_password(SENHA))
        self.assertEqual(perfil_de(maria), Perfil.FINANCEIRO)
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(RegistroAuditoria.objects.get(acao="equipe.cadastrar").depois["conta"], "existente")

    def test_email_de_quem_ja_e_da_equipe_leva_a_ficha(self):
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        r = self.cadastrar(email="PAULO@expressar.test", perfil="financeiro", eventos=[])
        self.assertContains(r, "Esta pessoa já é usuária da equipe")
        self.assertContains(r, self.ficha(paulo))
        self.assertEqual(paulo.membro_equipe.perfil, "produtor")  # sem mudança silenciosa de perfil

    def test_erro_preserva_dados_e_resume(self):
        tela = self.cadastrar(nome="", eventos=[]).content.decode()
        self.assertIn('class="resumo-erros"', tela)
        self.assertIn('href="#nome"', tela)
        self.assertIn('value="portaria" data-sistema="0" checked', tela)
        self.assertIn('value="eva@expressar.test"', tela)

    def test_resumo(self):
        self.assertEqual(equipe.resumo("Eva", "portaria", [self.e]), "Eva · Portaria · Festival Expressar 2026")
        self.assertEqual(equipe.resumo("Eva", "financeiro", []), "Eva · Financeiro · Sistema (todos os espetáculos)")
        self.assertEqual(equipe.resumo("Eva", "bilheteria", []), "Eva · Bilheteria · Selecione os espetáculos")
        varios = [self.evento(f"Mostra {i}") for i in range(4)]
        self.assertEqual(equipe.resumo("Eva", "bilheteria", varios), "Eva · Bilheteria · 4 espetáculos")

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
        eva.membro_equipe.eventos_permitidos.set([self.e])
        bruno = membro("bruno@expressar.test", Perfil.BILHETERIA)
        bruno.membro_equipe.eventos_permitidos.set([self.e, self.evento("Mostra de Inverno")])
        membro("caio@expressar.test", Perfil.BILHETERIA)
        url = reverse("configuracoes:equipe")
        tela = self.client.get(url).content.decode()
        for texto in ("Usuários", "Novo usuário", "Nome e e-mail", "Acesso", "Situação", "Sistema", "Festival Expressar 2026",
                      "2 espetáculos", "Ver espetáculos", "Mostra de Inverno", "Nenhum espetáculo",
                      "Sem espetáculo válido: sem acesso até regularizar", "Suspenso", "Nunca entrou", "(você)", "Editar"):
            self.assertIn(texto, tela)
        for texto in ("Convidar", "Reenviar", "Convidado", "Convite"):
            self.assertNotIn(texto, tela)
        self.assertContains(self.client.get(url, {"perfil": "produtor"}), "paulo@expressar.test")
        self.assertNotContains(self.client.get(url, {"perfil": "produtor"}), "fabi@expressar.test")
        self.assertNotContains(self.client.get(url, {"situacao": "suspenso"}), "paulo@expressar.test")
        self.assertContains(self.client.get(url, {"q": "EVA"}), "eva@expressar.test")

    def test_salvar_volta_para_a_busca_e_destaca_a_pessoa(self):
        eva = membro("eva@expressar.test", Perfil.PORTARIA)
        eva.membro_equipe.eventos_permitidos.set([self.e])
        self.client.get(reverse("configuracoes:equipe"), {"perfil": "portaria"})
        r = self.salvar(eva, perfil="portaria", eventos=[self.e.pk])
        self.assertRedirects(r, reverse("configuracoes:equipe") + "?perfil=portaria", fetch_redirect_response=False)
        self.assertContains(self.client.get(r.url), "linha-destaque")
        self.salvar(eva, perfil="financeiro")
        self.assertContains(self.client.get(reverse("configuracoes:equipe") + "?perfil=portaria"),
                            "agora não aparece com estes filtros")


class Edicao(ComEquipe):
    def setUp(self):
        super().setUp()
        self.eva = membro("eva@expressar.test", Perfil.PORTARIA)
        self.eva.membro_equipe.eventos_permitidos.set([self.e])

    def test_desmarcar_o_ultimo_espetaculo_mantem_os_vinculos(self):
        r = self.salvar(self.eva, perfil="portaria")
        self.assertContains(r, "Selecione pelo menos um espetáculo.")
        m = MembroEquipe.objects.get(usuario=self.eva)
        self.assertEqual((m.perfil, list(m.eventos_permitidos.all())), ("portaria", [self.e]))
        self.assertFalse(RegistroAuditoria.objects.filter(acao="equipe.alterar").exists())
        self.assertEqual(list(eventos_visiveis(self.eva, Evento.objects.all())), [self.e])  # nunca vira liberação geral

    def test_trocar_financeiro_por_bilheteria_e_voltar(self):
        fabi = membro("fabi@expressar.test", Perfil.FINANCEIRO)
        outro = self.evento("Mostra de Inverno")
        self.assertEqual(set(eventos_visiveis(fabi, Evento.objects.all())), {self.e, outro})
        self.assertContains(self.salvar(fabi, perfil="bilheteria"), "Selecione pelo menos um espetáculo.")
        self.assertEqual(perfil_de(fabi), Perfil.FINANCEIRO)
        r = self.salvar(fabi, perfil="bilheteria", eventos=[self.e.pk])
        self.assertEqual(r.status_code, 302)
        self.assertEqual((perfil_de(fabi), list(eventos_visiveis(fabi, Evento.objects.all()))), (Perfil.BILHETERIA, [self.e]))
        self.client.force_login(fabi)
        self.assertEqual(self.client.get(reverse("financeiro:recebimentos")).status_code, 403)
        self.assertEqual(self.client.get(reverse("bilheteria:lista")).status_code, 200)
        self.client.force_login(self.adm)
        r = self.salvar(fabi, perfil="financeiro", eventos=[self.e.pk])
        self.assertIn("A abrangência passou a Sistema: os vínculos com 1 espetáculo saíram",
                      self.client.get(r.url).content.decode())
        self.assertFalse(fabi.membro_equipe.eventos_permitidos.exists())
        self.assertEqual(set(eventos_visiveis(fabi, Evento.objects.all())), {self.e, outro})
        self.client.force_login(fabi)
        self.assertEqual(self.client.get(reverse("financeiro:recebimentos")).status_code, 200)
        self.assertEqual(self.client.get(reverse("bilheteria:lista")).status_code, 403)
        acoes = list(RegistroAuditoria.objects.filter(acao="equipe.alterar").order_by("pk").values_list("depois", flat=True))
        self.assertEqual([a["abrangencia"] for a in acoes], ["vinculada", "sistema"])

    def test_ficha_com_acoes_separadas_e_historico_sob_demanda(self):
        tela = self.client.get(self.ficha(self.eva)).content.decode()
        for texto in ("Salvar alterações", "Suspender acesso", "Histórico e último acesso", "Enviar link de primeiro acesso",
                      "Acesso salvo: Portaria · Festival Expressar 2026", 'data-vinculos-salvos="1"'):
            self.assertIn(texto, tela)
        self.assertLess(tela.index("Salvar alterações"), tela.index("Suspender acesso"))

    def test_enviar_link_de_primeiro_acesso(self):
        r = self.client.post(self.ficha(self.eva), {"acao": "primeiro_acesso"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/acesso/", mail.outbox[0].body)

    def test_suspender_e_reativar_operador_sem_vinculo_valido(self):
        self.client.post(self.ficha(self.eva), {"acao": "suspender"})
        self.assertIsNone(perfil_de(self.eva))
        Evento.objects.filter(pk=self.e.pk).update(status=Evento.Status.CANCELADO)
        tela = self.client.get(self.ficha(self.eva)).content.decode()
        self.assertIn("Sem espetáculo válido", tela)
        self.assertIn("Vínculo salvo com espetáculo cancelado: Festival Expressar 2026", tela)
        r = self.client.post(self.ficha(self.eva), {"acao": "reativar"}, follow=True)
        self.assertContains(r, "Sem espetáculo válido: selecione pelo menos um espetáculo")
        m = MembroEquipe.objects.get(usuario=self.eva)
        self.assertEqual(m.situacao, "suspenso")
        self.assertTrue(RegistroAuditoria.objects.filter(acao="equipe.suspender").exists())  # histórico preservado
        outro = self.evento("Mostra de Inverno")
        self.salvar(self.eva, perfil="portaria", eventos=[outro.pk])
        self.assertEqual(MembroEquipe.objects.get(usuario=self.eva).situacao, "suspenso")  # salvar não reativa
        self.client.post(self.ficha(self.eva), {"acao": "reativar"})
        self.assertEqual((perfil_de(self.eva), list(eventos_visiveis(self.eva, Evento.objects.all()))),
                         (Perfil.PORTARIA, [outro]))

    def test_sempre_fica_um_administrador_ativo(self):
        r = self.client.post(self.ficha(self.adm), {"acao": "suspender"}, follow=True)
        self.assertContains(r, "É o único Administrador ativo")
        self.assertContains(self.salvar(self.adm, perfil="produtor"), "É o único Administrador ativo")
        self.assertEqual(perfil_de(self.adm), Perfil.ADMINISTRADOR)

    def test_ultimo_acesso_ao_entrar(self):
        self.client.logout()
        self.client.post(reverse("login"), {"username": "eva@expressar.test", "password": SENHA})
        self.assertIn(SESSION_KEY, self.client.session)
        self.assertIsNotNone(MembroEquipe.objects.get(usuario=self.eva).ultimo_acesso_em)


class Revisao(ComEquipe):
    def test_lista_e_aplica_a_regra_nos_cadastros_antigos(self):
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        paulo.membro_equipe.eventos_permitidos.set([self.e])
        membro("caio@expressar.test", Perfil.BILHETERIA, situacao="suspenso")
        ConviteEquipe.objects.create(nome="Carla", email="carla@expressar.test", perfil=Perfil.PRODUTOR, token_hash="y" * 64,
                                     convidado_por=self.adm, expira_em=timezone.now() + timezone.timedelta(days=3))
        saida = StringIO()
        call_command("revisar_equipe", stdout=saida)
        texto = saida.getvalue()
        self.assertIn("nada foi alterado", texto)
        self.assertIn("paulo@expressar.test (Produtor): abrangência Sistema", texto)
        self.assertIn("caio@expressar.test (Bilheteria) (suspenso): sem espetáculo válido", texto)
        self.assertIn("Convite pendente para carla@expressar.test", texto)
        self.assertTrue(paulo.membro_equipe.eventos_permitidos.exists())
        call_command("revisar_equipe", "--aplicar", stdout=StringIO())
        self.assertFalse(paulo.membro_equipe.eventos_permitidos.exists())
        self.assertEqual(ConviteEquipe.objects.get().situacao, "cancelado")
        self.assertEqual(MembroEquipe.objects.get(usuario__email="caio@expressar.test").situacao, "suspenso")
        self.assertTrue(RegistroAuditoria.objects.filter(acao="equipe.revisar_abrangencia").exists())
        self.assertTrue(RegistroAuditoria.objects.filter(acao="equipe.encerrar_convite").exists())
