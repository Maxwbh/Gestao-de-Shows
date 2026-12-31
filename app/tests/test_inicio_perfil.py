"""Tela inicial e menu de cada perfil: ninguém da equipe cai na vitrine nem vê no menu o que não abre (HU-005)."""
from django.test import TestCase
from django.urls import reverse

from contas.models import MembroEquipe, Perfil, Usuario
from tests.test_compra import Comprador

SENHA = "senha-forte-123"


class InicioPorPerfil(TestCase):
    def membro(self, perfil):
        u = Usuario.objects.create_user(f"{perfil}@exemplo.test", SENHA, nome=perfil.title())
        MembroEquipe.objects.create(usuario=u, perfis=[perfil])
        return u

    def entrar(self, email):
        return self.client.post(reverse("login"), {"username": email, "password": SENHA})

    def test_cada_perfil_entra_na_sua_tela(self):
        destinos = {Perfil.ADMINISTRADOR: "eventos:lista", Perfil.PRODUTOR: "eventos:lista",
                    Perfil.FINANCEIRO: "financeiro:recebimentos", Perfil.PORTARIA: "portaria:lista",
                    Perfil.BILHETERIA: "bilheteria:lista"}
        for perfil, rota in destinos.items():
            with self.subTest(perfil=perfil):
                u = self.membro(perfil)
                r = self.entrar(u.email)
                self.assertRedirects(r, reverse(rota), fetch_redirect_response=False)
                self.assertEqual(self.client.get(reverse(rota)).status_code, 200)
                self.client.logout()

    def test_comprador_vai_a_vitrine(self):
        Usuario.objects.create_user("maria@exemplo.test", SENHA, nome="Maria")
        self.assertRedirects(self.entrar("maria@exemplo.test"), reverse("inicio"), fetch_redirect_response=False)
        self.assertNotContains(self.client.get(reverse("inicio")), "Painel</a>")

    def test_equipe_tem_o_link_do_painel_no_site(self):
        self.client.force_login(self.membro(Perfil.FINANCEIRO))
        self.assertContains(self.client.get(reverse("inicio")), f'href="{reverse("financeiro:recebimentos")}"')

    def test_menu_do_financeiro_so_com_o_que_abre(self):
        self.client.force_login(self.membro(Perfil.FINANCEIRO))
        menu = self.client.get(reverse("financeiro:recebimentos")).content.decode()
        for rota in ["eventos:lista", "portaria:lista", "cupons:lista", "cadastros:locais", "cadastros:emails"]:
            self.assertNotIn(f'href="{reverse(rota)}"', menu, rota)
        for rota in ["financeiro:reembolsos", "financeiro:conciliacao", "financeiro:chargebacks", "cadastros:clientes"]:
            self.assertIn(f'href="{reverse(rota)}"', menu, rota)
            self.assertEqual(self.client.get(reverse(rota)).status_code, 200, rota)


class FinanceiroChegaAosRelatorios(Comprador):
    def test_recebimentos_leva_a_participantes_e_bordero(self):
        u = Usuario.objects.create_user("fin@exemplo.test", SENHA, nome="Fabiana")
        MembroEquipe.objects.create(usuario=u, perfis=[Perfil.FINANCEIRO])
        self.client.force_login(u)
        pagina = self.client.get(reverse("financeiro:recebimentos"), {"evento": self.e.pk})
        for rota in ["eventos:participantes", "eventos:bordero"]:
            self.assertContains(pagina, f'href="{reverse(rota, args=[self.e.pk])}"')
            aba = self.client.get(reverse(rota, args=[self.e.pk]))
            self.assertEqual(aba.status_code, 200, rota)
            # A trilha volta aos Recebimentos, não a Meus eventos (que o Financeiro não abre).
            self.assertNotContains(aba, f'href="{reverse("eventos:lista")}"')
            self.assertNotContains(aba, f'href="{reverse("eventos:painel", args=[self.e.pk])}"')
