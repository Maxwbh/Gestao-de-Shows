"""Salvamento automático do rascunho na etapa Básico (HU-141)."""
from django.urls import reverse

from eventos.models import Evento
from tests.test_eventos import Base


class Autosalvar(Base):
    def setUp(self):
        self.client.force_login(self.adm)

    def autosalvar(self, url, **dados):
        return self.client.post(url, {"acao": "autosalvar", "classificacao": "livre", "descricao": "", **dados})

    def test_cria_o_rascunho_e_depois_atualiza_o_mesmo(self):
        r = self.autosalvar(reverse("eventos:novo"), nome="Mostra de Inverno")
        self.assertEqual(r.status_code, 200)
        j = r.json()
        evento = Evento.objects.get()
        self.assertEqual((j["ok"], j["url"]), (True, reverse("eventos:basico", args=[evento.pk])))
        self.assertRegex(j["hora"], r"^\d\d:\d\d$")
        self.assertEqual(evento.status, Evento.Status.RASCUNHO)
        r = self.autosalvar(j["url"], nome="Mostra de Inverno 2027", descricao="Turmas avançadas")
        self.assertTrue(r.json()["ok"])
        self.assertEqual(Evento.objects.count(), 1)
        evento.refresh_from_db()
        self.assertEqual((evento.nome, evento.descricao), ("Mostra de Inverno 2027", "Turmas avançadas"))

    def test_sem_nome_nao_salva_e_diz_o_motivo(self):
        r = self.autosalvar(reverse("eventos:novo"), nome="  ")
        self.assertEqual(r.status_code, 422)
        self.assertIn("Informe o nome", r.json()["erro"])
        self.assertFalse(Evento.objects.exists())

    def test_publicado_nao_salva_sozinho(self):
        evento = Evento.objects.create(nome="No ar", slug="no-ar", criado_por=self.adm, status=Evento.Status.PUBLICADO)
        url = reverse("eventos:basico", args=[evento.pk])
        r = self.autosalvar(url, nome="Mudou")
        self.assertEqual(r.status_code, 409)
        evento.refresh_from_db()
        self.assertEqual(evento.nome, "No ar")
        self.assertNotContains(self.client.get(url), "data-autosalvar")

    def test_tela_do_rascunho_mostra_a_hora_e_o_script(self):
        r = self.client.get(reverse("eventos:novo"))
        self.assertContains(r, "data-autosalvar")
        self.assertContains(r, "rascunho.js")
        self.assertContains(r, "Tentar novamente")
        url = self.autosalvar(reverse("eventos:novo"), nome="Mostra").json()["url"]
        self.assertContains(self.client.get(url), "Salvo às")

    def test_lista_mostra_rascunho_com_etapa_e_continuar(self):
        self.autosalvar(reverse("eventos:novo"), nome="Mostra A")
        self.autosalvar(reverse("eventos:novo"), nome="Mostra B")
        r = self.client.get(reverse("eventos:lista"))
        self.assertContains(r, "Continuar rascunho", count=2)
        self.assertContains(r, "Parou em:")
