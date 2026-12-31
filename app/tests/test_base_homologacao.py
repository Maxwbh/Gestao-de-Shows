"""Base de teste da homologação: só na homologação, equipe com senha aleatória e o Festival publicado."""
import io
import re

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse

from contas.models import MembroEquipe, Perfil, Usuario
from eventos.models import Evento, JanelaVenda
from ingressos.models import TipoIngresso
from kits.models import Kit
from pagamentos.models import Cobranca
from pedidos.models import Pedido

EMAILS = {"admin": "ana@homolog.test", "produtor": "paulo@homolog.test", "financeiro": "fabiana@homolog.test",
          "portaria": "eva@homolog.test", "bilheteria": "caio@homolog.test"}


def rodar(**mudar):
    saida = io.StringIO()
    call_command("base_homologacao", *[f"--{k}={v}" for k, v in {**EMAILS, **mudar}.items()], stdout=saida)
    return saida.getvalue()


class BaseHomologacao(TestCase):
    @override_settings(DEBUG=False, AMBIENTE="producao")
    def test_nao_roda_em_producao(self):
        with self.assertRaisesMessage(CommandError, "Só na homologação"):
            rodar()
        self.assertFalse(Evento.objects.exists())

    @override_settings(DEBUG=False, AMBIENTE="homologacao")
    def test_cria_equipe_e_festival(self):
        saida = rodar()
        self.assertIn("/e/festival-expressar", saida)  # link da página do evento, não /eventos/
        perfis = {email: p[0] for email, p in MembroEquipe.objects.values_list("usuario__email", "perfis")}
        self.assertEqual(perfis, {"ana@homolog.test": Perfil.ADMINISTRADOR, "paulo@homolog.test": Perfil.PRODUTOR,
                                  "fabiana@homolog.test": Perfil.FINANCEIRO, "eva@homolog.test": Perfil.PORTARIA,
                                  "caio@homolog.test": Perfil.BILHETERIA})
        # Senha aleatória, mostrada uma vez, que entra.
        senha = re.search(r"paulo@homolog\.test\s+(\S+)", saida).group(1)
        self.assertTrue(Usuario.objects.get(email="paulo@homolog.test").check_password(senha))
        self.assertNotIn("senha-demo", saida)
        festival = Evento.objects.get()
        self.assertEqual(festival.status, Evento.Status.PUBLICADO)
        eva = MembroEquipe.objects.get(usuario__email="eva@homolog.test")
        self.assertEqual([a.evento for a in eva.acessos.all()], [festival])  # Portaria com evento específico
        self.assertEqual(TipoIngresso.objects.filter(evento=festival).count(), 2)
        self.assertTrue(Kit.objects.filter(evento=festival, nome="Kit Expressar").exists())
        self.assertEqual(set(JanelaVenda.objects.filter(evento=festival).values_list("estado_manual", flat=True)),
                         {JanelaVenda.Manual.ABERTA})
        # Nada de pedidos ou cobranças: vêm do sandbox.
        self.assertFalse(Pedido.objects.exists() or Cobranca.objects.exists())
        self.assertIn("Testar conexão", saida)
        self.assertEqual(self.client.get(reverse("pagina_evento", args=[festival.slug])).status_code, 200)
        # De novo, recusa: o banco já tem eventos.
        with self.assertRaisesMessage(CommandError, "já tem eventos"):
            rodar()

    @override_settings(DEBUG=False, AMBIENTE="homologacao")
    def test_admin_criado_antes_mantem_a_senha(self):
        Usuario.objects.create_superuser("ana@homolog.test", "senha-do-admin-123", nome="Ana")
        saida = rodar()
        self.assertIn("já existia", saida)
        self.assertTrue(Usuario.objects.get(email="ana@homolog.test").check_password("senha-do-admin-123"))

    @override_settings(DEBUG=False, AMBIENTE="homologacao")
    def test_emails_invalidos_ou_repetidos(self):
        with self.assertRaisesMessage(CommandError, "E-mail inválido"):
            rodar(produtor="paulo")
        with self.assertRaisesMessage(CommandError, "diferente"):
            rodar(produtor=EMAILS["admin"])
