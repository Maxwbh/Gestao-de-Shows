"""Homologação no Render + Supabase: banco por URL, Storage privado, mídia pública e e-mail pela Brevo."""
import base64
import json
import re
from io import BytesIO, StringIO
from pathlib import Path
from unittest import mock

from django.core.exceptions import SuspiciousFileOperation
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.core.mail import EmailMessage
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.http import Http404
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings

from comum import views
from comum.armazenamento import SupabaseStorage
from comum.banco import config_da_url
from comum.email_brevo import BrevoBackend

RAIZ = Path(__file__).resolve().parents[2]


class BancoPorUrl(SimpleTestCase):
    def test_pooler_em_modo_sessao(self):
        c = config_da_url("postgresql://postgres.abc:s%40nha@aws-0-us-east-2.pooler.supabase.com:5432/postgres")
        self.assertEqual((c["USER"], c["PASSWORD"], c["HOST"], c["PORT"], c["NAME"]),
                         ("postgres.abc", "s@nha", "aws-0-us-east-2.pooler.supabase.com", "5432", "postgres"))
        self.assertEqual(c["OPTIONS"], {"sslmode": "require"})
        self.assertNotIn("CONN_MAX_AGE", c)

    def test_pooler_em_modo_transacao_sem_cursor_no_servidor(self):
        c = config_da_url("postgres://u:p@host:6543/postgres?sslmode=verify-full")
        self.assertEqual((c["CONN_MAX_AGE"], c["DISABLE_SERVER_SIDE_CURSORS"]), (0, True))
        self.assertEqual(c["OPTIONS"]["sslmode"], "verify-full")

    def test_url_que_nao_e_postgres(self):
        with self.assertRaises(ValueError):
            config_da_url("mysql://u:p@host/db")


class SchemaIsolado(SimpleTestCase):
    """Supabase compartilhado com outros sistemas: tudo no schema gestao_shows, nada no public."""

    URL = "postgresql://postgres.abc:x@aws-0-us-east-2.pooler.supabase.com:5432/postgres"

    def test_search_path_no_inicio_da_conexao(self):
        from comum.banco import schema_do_ambiente

        c = config_da_url(self.URL, schema_do_ambiente(""))
        self.assertEqual(c["OPTIONS"]["options"], "-c search_path=gestao_shows,extensions")
        self.assertEqual(schema_do_ambiente("lista_teste"), "lista_teste")

    def test_public_desliga_o_isolamento(self):
        self.assertNotIn("options", config_da_url(self.URL, "public")["OPTIONS"])

    def test_recusa_pooler_de_transacao_options_na_url_e_nome_invalido(self):
        from comum.banco import schema_do_ambiente

        with self.assertRaisesMessage(ValueError, "modo sessão (porta 5432)"):
            config_da_url(self.URL.replace(":5432", ":6543"), "gestao_shows")
        with self.assertRaisesMessage(ValueError, "Tire o parâmetro options"):
            config_da_url(self.URL + "?options=-c%20search_path%3Dpublic", "gestao_shows")
        for nome in ("Gestao", "x;drop", "1abc", "a-b"):
            with self.assertRaises(ValueError):
                schema_do_ambiente(nome)

    def test_render_prepara_o_schema_antes_e_protege_depois_do_migrate(self):
        script = (RAIZ / "app" / "config" / "render.sh").read_text(encoding="utf-8")
        self.assertLess(script.index("preparar_banco\n"), script.index("migrate --noinput"))
        self.assertLess(script.index("migrate --noinput"), script.index("preparar_banco --rls"))


class Resposta:
    def __init__(self, status=200, corpo=b"", cabecalhos=None):
        self.status, self._corpo, self.headers = status, corpo, cabecalhos or {}

    def read(self):
        return self._corpo

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


@override_settings(MEDIA_URL="/media/")
class StorageDoSupabase(SimpleTestCase):
    def setUp(self):
        self.s = SupabaseStorage(url="https://proj.supabase.co", chave="sb_secret_x", bucket="gestao-shows")
        self.pedidos = []

    def responder(self, *respostas):
        fila = list(respostas)

        def urlopen(pedido, timeout=None):
            self.pedidos.append(pedido)
            return fila.pop(0)
        return mock.patch("comum.armazenamento.urllib.request.urlopen", side_effect=urlopen)

    def test_envia_com_a_chave_de_servico_no_bucket_privado(self):
        with self.responder(Resposta(404), Resposta(200)):
            nome = self.s.save("ingressos/a.pdf", ContentFile(b"%PDF", name="a.pdf"))
        envio = self.pedidos[-1]
        self.assertEqual(nome, "ingressos/a.pdf")
        self.assertEqual((envio.get_method(), envio.full_url),
                         ("POST", "https://proj.supabase.co/storage/v1/object/gestao-shows/ingressos/a.pdf"))
        self.assertEqual(envio.get_header("Apikey"), "sb_secret_x")
        self.assertIsNone(envio.get_header("Authorization"))  # chave nova só no apikey
        self.assertEqual(envio.get_header("Content-type"), "application/pdf")
        self.assertEqual(envio.data, b"%PDF")

    def test_nome_repetido_ganha_sufixo(self):
        with self.responder(Resposta(200), Resposta(404), Resposta(200)):
            nome = self.s.save("eventos/capa.png", ContentFile(b"png", name="capa.png"))
        self.assertNotEqual(nome, "eventos/capa.png")
        self.assertTrue(nome.startswith("eventos/capa_") and nome.endswith(".png"))

    def test_chave_legada_tambem_no_authorization(self):
        s = SupabaseStorage(url="https://p.supabase.co", chave="eyJabc", bucket="b")
        with mock.patch("comum.armazenamento.urllib.request.urlopen", return_value=Resposta(200)) as urlopen:
            self.assertTrue(s.exists("eventos/x.png"))
        self.assertEqual(urlopen.call_args[0][0].get_header("Authorization"), "Bearer eyJabc")

    def test_abre_e_le(self):
        with self.responder(Resposta(200, b"conteudo")):
            with self.s.open("lgpd/x.json") as f:
                self.assertEqual(f.read(), b"conteudo")

    def test_arquivo_que_nao_existe(self):
        with self.responder(Resposta(400, b'{"error":"not_found"}')), self.assertRaises(FileNotFoundError):
            self.s.open("eventos/nao.png")

    def test_caminho_com_volta_de_pasta_e_recusado(self):
        with self.assertRaises(SuspiciousFileOperation):
            self.s._objeto("eventos/../lgpd/x.json")
        self.assertFalse(self.s.exists("../x"))

    def test_url_sempre_pelo_proprio_site(self):
        self.assertEqual(self.s.url("eventos/capa 1.png"), "/media/eventos/capa%201.png")
        self.assertNotIn("supabase", self.s.url("ingressos/a.pdf"))

    def test_apaga(self):
        with self.responder(Resposta(200)):
            self.s.delete("reembolsos/c.pdf")
        pedido = self.pedidos[-1]
        self.assertEqual(pedido.get_method(), "DELETE")
        self.assertEqual(json.loads(pedido.data), {"prefixes": ["reembolsos/c.pdf"]})

    def test_cria_o_bucket_privado(self):
        with self.responder(Resposta(200, b"{}")):
            self.assertEqual(self.s.garantir_bucket(), "criado")
        self.assertIs(json.loads(self.pedidos[-1].data)["public"], False)


class MidiaPublica(SimpleTestCase):
    def setUp(self):
        import tempfile
        self.pasta = tempfile.mkdtemp()
        self.storage = FileSystemStorage(location=self.pasta)
        for nome in ("eventos/capa.png", "ingressos/a.pdf", "lgpd/x.json", "reembolsos/c.pdf", "prestacao/f.jpg"):
            self.storage.save(nome, ContentFile(b"x"))
        self.patch = mock.patch("django.core.files.storage.default_storage", self.storage)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.rf = RequestFactory()

    def test_pasta_publica_sai_com_cache(self):
        resposta = views.midia_publica(self.rf.get("/media/eventos/capa.png"), "eventos/capa.png")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta["Content-Type"], "image/png")
        self.assertIn("max-age", resposta["Cache-Control"])
        resposta.close()

    def test_pastas_privadas_nunca_saem(self):
        for caminho in ("ingressos/a.pdf", "lgpd/x.json", "reembolsos/c.pdf", "prestacao/f.jpg",
                        "eventos/../lgpd/x.json", "eventos/nao-existe.png"):
            with self.subTest(caminho), self.assertRaises(Http404):
                views.midia_publica(self.rf.get("/media/" + caminho), caminho)


@override_settings(BREVO_API_KEY="xkeysib-teste", EMAIL_TIMEOUT=5, DEFAULT_FROM_EMAIL="Expressar <nao@exemplo.test>")
class EmailPelaBrevo(SimpleTestCase):
    def test_envia_texto_e_anexos(self):
        m = EmailMessage("Seu ingresso", "Oi!", to=["maria@exemplo.test"])
        m.attach("ingresso.pdf", b"%PDF-1", "application/pdf")
        m.attach("agenda.ics", "BEGIN:VCALENDAR", "text/calendar")
        with mock.patch("comum.email_brevo.urllib.request.urlopen", return_value=Resposta(201)) as urlopen:
            self.assertEqual(BrevoBackend().send_messages([m]), 1)
        pedido = urlopen.call_args[0][0]
        corpo = json.loads(pedido.data)
        self.assertEqual(pedido.full_url, "https://api.brevo.com/v3/smtp/email")
        self.assertEqual(pedido.get_header("Api-key"), "xkeysib-teste")
        self.assertEqual(corpo["sender"], {"email": "nao@exemplo.test", "name": "Expressar"})
        self.assertEqual(corpo["to"], [{"email": "maria@exemplo.test"}])
        self.assertEqual([a["name"] for a in corpo["attachment"]], ["ingresso.pdf", "agenda.ics"])
        self.assertEqual(base64.b64decode(corpo["attachment"][0]["content"]), b"%PDF-1")

    def test_falha_vira_erro_sem_dados_pessoais_no_log(self):
        import urllib.error
        erro = urllib.error.HTTPError("https://api.brevo.com", 401, "Unauthorized", {}, BytesIO(b""))
        m = EmailMessage("A", "B", to=["maria@exemplo.test"])
        with mock.patch("comum.email_brevo.urllib.request.urlopen", side_effect=erro), \
                self.assertLogs("comum.email_brevo", "WARNING") as logs, self.assertRaises(OSError):
            BrevoBackend().send_messages([m])
        self.assertNotIn("maria", " ".join(logs.output))
        self.assertEqual(BrevoBackend(fail_silently=True).send_messages([]), 0)


class Blueprint(SimpleTestCase):
    def test_variaveis_do_render_existem_no_codigo(self):
        yaml = (RAIZ / "render.yaml").read_text()
        chaves = set(re.findall(r"- key: ([A-Z_]+)", yaml))
        lidas = set()
        for arquivo in ("base.py", "prod.py"):
            lidas |= set(re.findall(r'env(?:_lista)?\("([A-Z_]+)"', (RAIZ / "app/config/settings" / arquivo).read_text()))
        lidas |= {"DJANGO_SETTINGS_MODULE", "DATABASE_URL", "WEB_CONCURRENCY", "WEB_THREADS", "WEB_TIMEOUT"}
        self.assertEqual(chaves - lidas, set())
        self.assertNotRegex(yaml, r"(sb_secret_[A-Za-z0-9]|xkeysib-[a-f0-9]|eyJ[A-Za-z0-9])")  # nenhum segredo no arquivo

    def test_gunicorn_sem_socket_de_controle(self):
        """O usuário app não tem pasta pessoal: o socket do gunicornc em $HOME/.gunicorn dava "Permission denied"."""
        config = {}
        exec((RAIZ / "app/config/gunicorn.py").read_text(), config)
        self.assertIs(config["control_socket_disable"], True)

    def test_inicio_sobe_migracao_celery_e_gunicorn(self):
        script = (RAIZ / "app/config/render.sh").read_text()
        for trecho in ("migrate --noinput", "preparar_storage", "celery -A config worker -B -l info --pool solo", "exec gunicorn"):
            self.assertIn(trecho, script)

    def test_pastas_publicas_iguais_as_do_caddy(self):
        caddy = (RAIZ / "deploy/Caddyfile").read_text()
        no_caddy = set(re.findall(r"/media/([a-z]+)/\*", caddy))
        self.assertEqual(no_caddy, set(views.PASTAS_PUBLICAS))


class PrepararBanco(TestCase):
    """Comando que cria o schema isolado (antes do migrate) e liga o RLS (depois)."""

    def test_sem_schema_isolado_nao_faz_nada(self):
        saida = StringIO()
        call_command("preparar_banco", stdout=saida)
        self.assertIn("nada a fazer", saida.getvalue())

    @override_settings(DB_SCHEMA="teste_isolado")
    def test_cria_o_schema_e_recusa_unaccent_fora_do_alcance(self):
        with connection.cursor() as c:
            c.execute("SET search_path TO teste_isolado, extensions")
        # No banco de teste a unaccent está no public, que este sistema não enxerga quando isolado.
        with self.assertRaisesMessage(CommandError, "ALTER EXTENSION unaccent SET SCHEMA extensions"):
            call_command("preparar_banco", stdout=StringIO())
        with connection.cursor() as c:
            c.execute("SELECT 1 FROM pg_namespace WHERE nspname = 'teste_isolado'")
            self.assertIsNotNone(c.fetchone())

    @override_settings(DB_SCHEMA="teste_isolado")
    def test_rls_em_todas_as_tabelas_do_schema(self):
        with connection.cursor() as c:
            c.execute("CREATE SCHEMA teste_isolado; CREATE TABLE teste_isolado.a (id int); CREATE TABLE teste_isolado.b (id int)")
        saida = StringIO()
        call_command("preparar_banco", "--rls", stdout=saida)
        self.assertIn("RLS ligado em 2 tabela(s)", saida.getvalue())
        with connection.cursor() as c:
            c.execute("SELECT count(*) FROM pg_tables WHERE schemaname = 'teste_isolado' AND rowsecurity")
            self.assertEqual(c.fetchone()[0], 2)
