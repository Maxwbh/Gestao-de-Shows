"""Equipe: convite e usuários (HU-004) com os perfis da HU-005."""
import re
from datetime import timedelta

from django.core import mail
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone

from contas import equipe
from contas.models import ConviteEquipe, MembroEquipe, Perfil, Usuario
from contas.permissoes import perfil_de
from privacidade.models import RegistroAuditoria
from tests.test_eventos import Base, membro

SENHA = "senha-forte-123"


@override_settings(SITE_URL="http://testserver")
class ComEquipe(Base):
    def setUp(self):
        self.e = self.evento()
        self.client.force_login(self.adm)

    def convidar(self, **extra):
        dados = {"nome": "Eva Martins", "email": "Eva@Expressar.test", "perfil": "portaria", "eventos": [self.e.pk]}
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(reverse("configuracoes:equipe_convidar"), dados | extra)

    def link(self, indice=-1):
        return re.search(r"http://testserver(/convite/\S+/)", mail.outbox[indice].body).group(1)


class EscolhaDeAcesso(ComEquipe):
    def test_convite_exige_escolha_explicita(self):
        dados = {"perfil": "produtor", "eventos": [], "escolher_eventos": "1"}
        self.assertContains(self.convidar(**dados), "Escolha pelo menos um evento ou marque Todos os eventos")
        self.assertFalse(ConviteEquipe.objects.exists())
        self.assertEqual(self.convidar(todos="1", **dados).status_code, 302)
        self.assertFalse(ConviteEquipe.objects.get().eventos_permitidos.exists())

    def test_portaria_e_selecao_conflitante(self):
        self.assertContains(self.convidar(todos="1"), "A Portaria só valida ingressos dos eventos marcados")
        self.assertContains(self.convidar(perfil="produtor", todos="1"), "Escolha todos os eventos ou")
        self.assertFalse(ConviteEquipe.objects.exists())


class Lista(ComEquipe):
    def test_so_o_administrador(self):
        self.client.force_login(membro("paulo@expressar.test", Perfil.PRODUTOR))
        self.assertEqual(self.client.get(reverse("configuracoes:equipe")).status_code, 403)

    def test_lista_filtros_e_menu(self):
        membro("paulo@expressar.test", Perfil.PRODUTOR)
        membro("fabi@expressar.test", Perfil.FINANCEIRO, situacao="suspenso")
        self.convidar()
        url = reverse("configuracoes:equipe")
        tela = self.client.get(url)
        for texto in ("Equipe", "Convidar pessoa", "paulo@expressar.test", "Suspenso", "Convidado", "eva@expressar.test",
                      "Nunca entrou", "Todos os eventos", "Festival Expressar 2026", "Reenviar", "(você)"):
            self.assertContains(tela, texto)
        self.assertContains(self.client.get(url, {"perfil": "produtor"}), "paulo@expressar.test")
        self.assertNotContains(self.client.get(url, {"perfil": "produtor"}), "fabi@expressar.test")
        self.assertNotContains(self.client.get(url, {"situacao": "suspenso"}), "paulo@expressar.test")
        self.assertContains(self.client.get(url, {"q": "EVA"}), "eva@expressar.test")


class Convite(ComEquipe):
    def test_convite_com_perfil_e_eventos_vale_7_dias(self):
        r = self.convidar()
        self.assertRedirects(r, reverse("configuracoes:equipe"))
        c = ConviteEquipe.objects.get()
        self.assertEqual((c.email, c.perfil, c.situacao), ("eva@expressar.test", "portaria", "pendente"))
        self.assertEqual(list(c.eventos_permitidos.all()), [self.e])
        self.assertAlmostEqual(c.expira_em, timezone.now() + timedelta(days=7), delta=timedelta(minutes=1))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Portaria", mail.outbox[0].body)
        token = self.link().split("/")[2]
        self.assertNotEqual(c.token_hash, token)  # só o hash fica no banco
        self.assertTrue(RegistroAuditoria.objects.filter(acao="equipe.convidar").exists())

    def test_validacoes(self):
        self.convidar()
        self.assertContains(self.convidar(), "Já existe um convite pendente para este e-mail")
        self.assertContains(self.convidar(email="ana@expressar.test"), "Esta pessoa já faz parte da equipe")
        self.assertContains(self.convidar(email="outra@x.test", eventos=[]), "Escolha pelo menos um evento. A Portaria")
        self.assertContains(self.convidar(email="nao-e-email", nome=""), "Informe um e-mail válido")

    def test_aceitar_criando_a_conta(self):
        self.convidar()
        self.client.logout()
        link = self.link()
        tela = self.client.get(link)
        self.assertContains(tela, "Criar senha e entrar na equipe")
        self.assertContains(tela, "Portaria")
        self.assertContains(self.client.post(link, {"nome": "Eva", "senha": "123", "senha2": "123"}), "senha", status_code=200)
        r = self.client.post(link, {"nome": "Eva Martins", "senha": SENHA, "senha2": SENHA})
        self.assertRedirects(r, reverse("portaria:lista"), fetch_redirect_response=False)
        u = Usuario.objects.get(email="eva@expressar.test")
        self.assertIsNotNone(u.email_confirmado_em)
        self.assertEqual(perfil_de(u), Perfil.PORTARIA)
        self.assertEqual(list(u.membro_equipe.eventos_permitidos.all()), [self.e])
        self.assertEqual(ConviteEquipe.objects.get().situacao, "aceito")
        self.assertContains(self.client.get(link), "já foi aceito", status_code=400)

    def test_aceitar_com_a_conta_que_ja_existe(self):
        Usuario.objects.create_user("eva@expressar.test", SENHA, nome="Eva")
        self.convidar(perfil="produtor", eventos=[])
        link = self.link()
        self.assertContains(self.client.get(link), "Você entrou como ana@expressar.test")  # outra conta
        self.client.logout()
        self.assertContains(self.client.get(link), "Entrar e aceitar")
        self.client.login(username="eva@expressar.test", password=SENHA)
        self.assertRedirects(self.client.post(link), reverse("eventos:lista"), fetch_redirect_response=False)
        self.assertEqual(MembroEquipe.objects.get(usuario__email="eva@expressar.test").perfil, "produtor")

    def test_expirado_reenviar_e_cancelar(self):
        self.convidar()
        antigo = self.link()
        c = ConviteEquipe.objects.get()
        ConviteEquipe.objects.filter(pk=c.pk).update(expira_em=timezone.now() - timedelta(minutes=1))
        self.assertContains(self.client.get(reverse("configuracoes:equipe")), "Convite expirado")
        self.client.logout()
        self.assertContains(self.client.get(antigo), "Este convite expirou", status_code=400)
        self.client.force_login(self.adm)
        with self.captureOnCommitCallbacks(execute=True):
            self.client.post(reverse("configuracoes:equipe_convite", args=[c.pk]), {"acao": "reenviar"})
        novo = self.link()
        self.assertNotEqual(antigo, novo)
        self.client.logout()
        self.assertEqual(self.client.get(antigo).status_code, 400)
        self.assertEqual(self.client.get(novo).status_code, 200)
        self.client.force_login(self.adm)
        self.client.post(reverse("configuracoes:equipe_convite", args=[c.pk]), {"acao": "cancelar"})
        self.client.logout()
        self.assertContains(self.client.get(novo), "foi cancelado", status_code=400)
        self.assertEqual(RegistroAuditoria.objects.filter(acao__in=["equipe.reenviar_convite", "equipe.cancelar_convite"]).count(), 2)


class Membros(ComEquipe):
    def test_mudar_perfil_e_eventos_vale_no_proximo_clique(self):
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        m = paulo.membro_equipe
        r = self.client.post(reverse("configuracoes:equipe_membro", args=[m.pk]), {"perfil": "financeiro", "eventos": [self.e.pk]})
        self.assertRedirects(r, reverse("configuracoes:equipe"))
        m.refresh_from_db()
        self.assertEqual(m.perfil, "financeiro")
        self.assertEqual(list(m.eventos_permitidos.all()), [self.e])
        reg = RegistroAuditoria.objects.get(acao="equipe.alterar")
        self.assertEqual((reg.antes["perfil"], reg.depois["perfil"]), ("produtor", "financeiro"))
        self.client.force_login(paulo)
        self.assertEqual(self.client.get(reverse("eventos:lista")).status_code, 403)

    def test_suspender_corta_o_acesso_e_reativar_devolve(self):
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        url = reverse("configuracoes:equipe_membro", args=[paulo.membro_equipe.pk])
        self.client.post(url, {"acao": "suspender"})
        self.assertIsNone(perfil_de(paulo))
        self.assertIsNotNone(MembroEquipe.objects.get(usuario=paulo).suspenso_em)
        self.client.force_login(paulo)
        self.assertEqual(self.client.get(reverse("eventos:lista")).status_code, 403)
        self.client.force_login(self.adm)
        self.client.post(url, {"acao": "reativar"})
        self.assertEqual(perfil_de(paulo), Perfil.PRODUTOR)
        self.assertEqual(RegistroAuditoria.objects.filter(acao__in=["equipe.suspender", "equipe.reativar"]).count(), 2)

    def test_sempre_fica_um_administrador_ativo(self):
        m = self.adm.membro_equipe
        url = reverse("configuracoes:equipe_membro", args=[m.pk])
        self.assertContains(self.client.get(url), "É o único Administrador ativo")
        self.client.post(url, {"acao": "suspender"})
        self.assertEqual(MembroEquipe.objects.get(pk=m.pk).situacao, "ativo")
        self.assertContains(self.client.post(url, {"perfil": "produtor"}), "É o único Administrador ativo")
        self.assertEqual(MembroEquipe.objects.get(pk=m.pk).perfil, "administrador")
        membro("bia@expressar.test", Perfil.ADMINISTRADOR)
        self.client.post(url, {"perfil": "produtor"})
        self.assertEqual(MembroEquipe.objects.get(pk=m.pk).perfil, "produtor")

    def test_ultimo_acesso_ao_entrar(self):
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        self.client.logout()
        self.client.post(reverse("login"), {"username": "paulo@expressar.test", "password": SENHA})
        self.assertIsNotNone(MembroEquipe.objects.get(usuario=paulo).ultimo_acesso_em)

    def test_servico_nao_aceita_duas_vezes(self):
        self.convidar()
        c = ConviteEquipe.objects.get()
        u = Usuario.objects.create_user("eva@expressar.test", SENHA, nome="Eva")
        self.assertIsNotNone(equipe.aceitar(c, u))
        self.assertIsNone(equipe.aceitar(c, u))


class PlanoUxEquipe(ComEquipe):
    """Plano de UX, lote A (A1 e A2)."""

    def test_a1_perfis_com_descricao_e_tela_inicial(self):
        tela = self.client.get(reverse("configuracoes:equipe_convidar"))
        for texto in ("Configura a produtora, a equipe e os recebimentos", "Valida ingressos e registra entradas",
                      "Registra vendas presenciais", "Tela inicial: Recebimentos", "Tela inicial: Check-in",
                      "Acesso que será salvo"):
            self.assertContains(tela, texto)
        self.assertNotContains(tela, 'value="comprador"')
        self.assertNotContains(tela, 'checked>')  # convite começa sem perfil nem evento escolhido

    def test_a1_erro_preserva_selecao_resume_e_mostra_resumo_de_erros(self):
        tela = self.convidar(nome="", todos="1").content.decode()
        self.assertIn('class="resumo-erros"', tela)
        self.assertIn('href="#nome"', tela)
        self.assertIn('href="#eventos-campo"', tela)
        self.assertIn('value="portaria" checked', tela)
        self.assertIn(f'value="{self.e.pk}" checked', tela)
        self.assertIn('value="eva@expressar.test"', tela)
        self.assertFalse(ConviteEquipe.objects.exists())

    def test_a1_resumo_antes_de_confirmar(self):
        tela = self.convidar(nome="").content.decode()
        self.assertIn("Portaria · Festival Expressar 2026", tela)
        self.assertEqual(equipe.resumo("Eva Martins", "portaria", [self.e], False), "Eva Martins · Portaria · Festival Expressar 2026")
        varios = [self.evento(nome=f"Mostra {i}") for i in range(5)]
        self.assertEqual(equipe.resumo("Eva", "produtor", varios, False), "Eva · Produtor · 5 eventos")
        self.assertEqual(equipe.resumo("Eva", "produtor", [], True), "Eva · Produtor · Todos os eventos")

    def test_a1_edicao_invalida_mantem_o_acesso_anterior(self):
        eva = membro("eva@expressar.test", Perfil.PORTARIA)
        m = eva.membro_equipe
        m.eventos_permitidos.set([self.e])
        url = reverse("configuracoes:equipe_membro", args=[m.pk])
        for dados in ({"perfil": "portaria", "escolher_eventos": "1"}, {"perfil": "portaria", "escolher_eventos": "1", "todos": "1"},
                      {"perfil": "produtor", "escolher_eventos": "1"}, {"perfil": "portaria", "escolher_eventos": "1",
                                                                         "eventos": [self.e.pk, 99999]}):
            self.assertEqual(self.client.post(url, dados).status_code, 200)
            m.refresh_from_db()
            self.assertEqual((m.perfil, list(m.eventos_permitidos.all())), ("portaria", [self.e]))
        self.assertFalse(RegistroAuditoria.objects.filter(acao="equipe.alterar").exists())

    def test_a1_vinculo_com_evento_cancelado_fica_visivel(self):
        cancelado = self.evento(nome="Mostra Cancelada")
        cancelado.status = cancelado.Status.CANCELADO
        cancelado.save(update_fields=["status"])
        m = membro("eva@expressar.test", Perfil.PORTARIA).membro_equipe
        m.eventos_permitidos.set([self.e, cancelado])
        tela = self.client.get(reverse("configuracoes:equipe_membro", args=[m.pk]))
        self.assertContains(tela, "Vínculo salvo com evento cancelado: Mostra Cancelada")

    def test_a1_reativar_usa_o_acesso_salvo_e_avisa_pendencias(self):
        m = membro("eva@expressar.test", Perfil.PORTARIA, situacao="suspenso").membro_equipe
        m.eventos_permitidos.set([self.e])
        url = reverse("configuracoes:equipe_membro", args=[m.pk])
        tela = self.client.get(url)
        self.assertContains(tela, "A reativação devolve o acesso salvo: <strong>Portaria · Festival Expressar 2026</strong>", html=False)
        self.assertContains(tela, "data-aviso-pendente")
        r = self.client.post(url, {"acao": "reativar"}, follow=True)
        self.assertContains(r, "ativo de novo, com o acesso salvo: Portaria · Festival Expressar 2026")
        m.refresh_from_db()
        self.assertEqual((m.situacao, list(m.eventos_permitidos.all())), ("ativo", [self.e]))

    def test_a1_portaria_antiga_sem_evento_e_avisada(self):
        m = membro("eva@expressar.test", Perfil.PORTARIA, situacao="suspenso").membro_equipe
        tela = self.client.get(reverse("configuracoes:equipe_membro", args=[m.pk]))
        self.assertContains(tela, "Cadastro antigo: hoje esta pessoa da Portaria acessa todos os eventos")
        self.assertContains(tela, "<strong>Portaria · Todos os eventos</strong>", html=False)

    def test_a2_acao_conforme_a_situacao(self):
        membro("paulo@expressar.test", Perfil.PRODUTOR)
        membro("fabi@expressar.test", Perfil.FINANCEIRO, situacao="suspenso")
        self.convidar()
        tela = self.client.get(reverse("configuracoes:equipe"))
        for texto in ("Editar acesso", "Revisar e reativar", "Reenviar convite", "Cancelar convite"):
            self.assertContains(tela, texto)

    def test_a2_email_existente_leva_a_pessoa_ou_ao_convite(self):
        paulo = membro("paulo@expressar.test", Perfil.PRODUTOR)
        r = self.convidar(email="paulo@expressar.test", perfil="produtor", todos="1", eventos=[])
        self.assertContains(r, reverse("configuracoes:equipe_membro", args=[paulo.membro_equipe.pk]))
        self.assertContains(r, "Editar acesso")
        self.convidar()
        self.assertContains(self.convidar(), "Ver o convite e reenviar")

    def test_a2_salvar_volta_para_a_busca_e_destaca_a_pessoa(self):
        m = membro("paulo@expressar.test", Perfil.PRODUTOR).membro_equipe
        lista = reverse("configuracoes:equipe")
        self.client.get(lista, {"q": "paulo", "perfil": "produtor"})
        url = reverse("configuracoes:equipe_membro", args=[m.pk])
        self.assertContains(self.client.get(url), f'href="{lista}?q=paulo&amp;perfil=produtor"')
        r = self.client.post(url, {"perfil": "financeiro", "escolher_eventos": "1", "eventos": [self.e.pk]})
        self.assertRedirects(r, f"{lista}?q=paulo&perfil=produtor", fetch_redirect_response=False)
        tela = self.client.get(r.url)
        self.assertContains(tela, "Financeiro · Festival Expressar 2026")
        self.assertContains(tela, "agora não aparece com estes filtros (ativo, Financeiro)")  # mudou de perfil
        self.client.post(url, {"perfil": "financeiro", "escolher_eventos": "1", "todos": "1"})
        tela = self.client.get(f"{lista}?q=paulo")
        self.assertContains(tela, "linha-destaque")
        self.assertNotContains(self.client.get(lista), "linha-destaque")  # o destaque aparece uma vez
