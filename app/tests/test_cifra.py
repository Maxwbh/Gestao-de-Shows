"""Token bapi_ cifrado em repouso (comum.cifra, TextoCifrado)."""
from io import StringIO

from cryptography.fernet import Fernet
from django.core.checks import run_checks
from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command
from django.db import connection
from django.test import TestCase, override_settings

from comum import cifra
from configuracoes.models import ContaRecebimento

CHAVE_A = Fernet.generate_key().decode()
CHAVE_B = Fernet.generate_key().decode()


def bruto(pk):
    with connection.cursor() as c:
        c.execute("SELECT token_cobranca_api FROM configuracoes_contarecebimento WHERE id = %s", [pk])
        return c.fetchone()[0]


class Cifra(TestCase):
    def conta(self, token="bapi_segredo_123"):
        return ContaRecebimento.objects.create(id=1, banco="sicoob", chave_pix="pix@conta.test", token_cobranca_api=token)

    def test_banco_guarda_cifrado_e_o_codigo_le_claro(self):
        self.conta()
        guardado = bruto(1)
        self.assertTrue(guardado.startswith("fernet:"))
        self.assertNotIn("bapi_segredo_123", guardado)
        self.assertEqual(ContaRecebimento.objects.get().token_cobranca_api, "bapi_segredo_123")
        conta = ContaRecebimento.objects.get()
        conta.save()
        self.assertEqual(ContaRecebimento.objects.get().token_cobranca_api, "bapi_segredo_123")

    def test_vazio_continua_vazio(self):
        self.conta("")
        self.assertEqual(bruto(1), "")

    def test_texto_legado_e_lido_e_recifrado(self):
        self.conta()
        with connection.cursor() as c:
            c.execute("UPDATE configuracoes_contarecebimento SET token_cobranca_api = 'bapi_legado' WHERE id = 1")
        self.assertEqual(ContaRecebimento.objects.get().token_cobranca_api, "bapi_legado")
        call_command("recifrar_segredos", stdout=StringIO())
        self.assertTrue(bruto(1).startswith("fernet:"))
        self.assertEqual(ContaRecebimento.objects.get().token_cobranca_api, "bapi_legado")

    def test_rotacao_de_chave(self):
        with override_settings(CHAVES_CIFRA=CHAVE_A):
            self.conta()
            antigo = bruto(1)
        with override_settings(CHAVES_CIFRA=f"{CHAVE_B},{CHAVE_A}"):
            self.assertEqual(ContaRecebimento.objects.get().token_cobranca_api, "bapi_segredo_123")
            call_command("recifrar_segredos", stdout=StringIO())
            self.assertNotEqual(bruto(1), antigo)
        with override_settings(CHAVES_CIFRA=CHAVE_B):
            self.assertEqual(ContaRecebimento.objects.get().token_cobranca_api, "bapi_segredo_123")
        with override_settings(CHAVES_CIFRA=CHAVE_A), self.assertRaisesMessage(ImproperlyConfigured, "DJANGO_CHAVES_CIFRA"):
            ContaRecebimento.objects.get()

    def test_chave_invalida(self):
        with override_settings(CHAVES_CIFRA="nao-e-chave"), self.assertRaisesMessage(ImproperlyConfigured, "chave Fernet"):
            cifra.cifrar("x")

    def test_checagem_de_producao(self):
        with override_settings(CHAVES_CIFRA=""):
            self.assertIn("comum.W001", [m.id for m in run_checks(include_deployment_checks=True)])
        with override_settings(CHAVES_CIFRA=CHAVE_A):
            self.assertNotIn("comum.W001", [m.id for m in run_checks(include_deployment_checks=True)])
