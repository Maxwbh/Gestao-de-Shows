"""Produção: Sentry sem dados pessoais, log de acesso sem query string e mídia privada fora do Caddy."""
import re
from unittest import mock

from django.apps import apps
from django.conf import settings
from django.db import models
from django.test import SimpleTestCase

from comum import observabilidade

DEPLOY = settings.BASE_DIR.parent / "deploy"
PUBLICAS = {"eventos", "incentivo", "locais", "produtora"}


class Sentry(SimpleTestCase):
    def test_sem_dsn_nao_liga(self):
        with mock.patch("sentry_sdk.init") as init:
            self.assertFalse(observabilidade.iniciar(""))
        init.assert_not_called()

    def test_com_dsn_liga_sem_dados_pessoais(self):
        with mock.patch("sentry_sdk.init") as init:
            self.assertTrue(observabilidade.iniciar("https://chave@sentry.exemplo/1", versao="abc123"))
        op = init.call_args.kwargs
        self.assertEqual(op["release"], "abc123")
        self.assertEqual(op["max_request_body_size"], "never")
        coleta = op["data_collection"]
        self.assertFalse(coleta["user_info"])
        self.assertFalse(coleta["stack_frame_variables"])
        self.assertFalse(coleta["database_query_data"])
        self.assertEqual(coleta["http_bodies"], [])
        for chave in ("cookies", "url_query_params"):
            self.assertEqual(coleta[chave], {"mode": "off"})
        self.assertEqual(coleta["http_headers"]["request"], {"mode": "off"})


class LogDeAcesso(SimpleTestCase):
    def test_sem_ip_e_sem_query_string(self):
        texto = (settings.BASE_DIR / "config" / "gunicorn.py").read_text()
        formato = re.search(r"access_log_format = '([^']+)'", texto).group(1)
        for proibido in ("%(h)s", "%(r)s", "%(q)s", "%(U)s?"):
            self.assertNotIn(proibido, formato)
        self.assertIn("%(U)s", formato)


class MidiaNoCaddy(SimpleTestCase):
    def test_caddy_serve_so_as_pastas_publicas(self):
        caddy = (DEPLOY / "Caddyfile").read_text()
        servidas = set(re.findall(r"/media/([a-z_]+)/\*", caddy))
        self.assertEqual(servidas, PUBLICAS)
        self.assertIn("handle /media/* {\n\t\trespond 404", caddy)

    def test_todo_arquivo_enviado_e_publico_ou_privado_por_decisao(self):
        """Campo de arquivo novo precisa entrar numa das listas: público (Caddy) ou só pela view."""
        privadas = {"ingressos", "lgpd", "prestacao", "reembolsos"}
        pastas = set()
        for modelo in apps.get_models():
            for campo in modelo._meta.get_fields():
                if isinstance(campo, models.FileField):
                    pastas.add(str(campo.upload_to).strip("/"))
        self.assertEqual(pastas, PUBLICAS | privadas)
