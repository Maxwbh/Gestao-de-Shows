"""Marco 0: o esqueleto responde, o login funciona e o worker recebe tarefas."""
from django.test import TestCase
from django.urls import reverse

from comum.tasks import ping
from contas.models import Usuario


class Esqueleto(TestCase):
    def test_saude_consulta_o_banco(self):
        r = self.client.get(reverse("saude"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"situacao": "ok"})

    def test_inicio(self):
        self.assertContains(self.client.get(reverse("inicio")), "Gestão de Shows")

    def test_login_por_email(self):
        Usuario.objects.create_user("Maria@Email.test", "senha-forte-123", nome="Maria")
        r = self.client.post(reverse("login"), {"username": "maria@email.test", "password": "senha-forte-123"})
        self.assertRedirects(r, reverse("inicio"))
        self.assertContains(self.client.get(reverse("inicio")), "Maria")

    def test_login_errado(self):
        r = self.client.post(reverse("login"), {"username": "x@x.test", "password": "errada"})
        self.assertContains(r, "E-mail ou senha incorretos.")

    def test_suporte_exige_equipe(self):
        self.assertEqual(self.client.get("/suporte/").status_code, 302)

    def test_superusuario(self):
        u = Usuario.objects.create_superuser("adm@expressar.test", "senha-forte-123", nome="Ana")
        self.assertTrue(u.is_staff and u.is_superuser and u.check_password("senha-forte-123"))

    def test_worker_recebe_tarefa(self):
        self.assertEqual(ping.delay().get(), "pong")
