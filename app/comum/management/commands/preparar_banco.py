"""Prepara o schema isolado no Postgres do Supabase compartilhado (homologação no Render).

Uso: python manage.py preparar_banco          (antes do migrate)
     python manage.py preparar_banco --rls    (depois do migrate)

O projeto do Supabase é o mesmo de outros sistemas, cada um no seu schema. Este comando:
- cria o schema DB_SCHEMA (padrão gestao_shows), se faltar, e confere que as conexões usam só ele;
- confere que a extensão unaccent (busca da portaria) está num schema que o search_path alcança;
- com --rls, liga o Row Level Security em todas as tabelas do schema e tira o acesso dos papéis da API
  pública do Supabase (anon e authenticated). O Django é dono das tabelas e continua lendo e gravando.
Não toca no public nem em schema de outro sistema. Sem DATABASE_URL (VPS, desenvolvimento), não faz nada.
"""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from comum.banco import SCHEMA_EXTENSOES

PAPEIS_DA_API = ("anon", "authenticated")


class Command(BaseCommand):
    help = "Cria o schema isolado deste sistema no Supabase compartilhado e, com --rls, protege as tabelas."

    def add_arguments(self, parser):
        parser.add_argument("--rls", action="store_true", help="Depois do migrate: liga o RLS e fecha a API pública.")

    def handle(self, *args, **opcoes):
        schema = getattr(settings, "DB_SCHEMA", "public")
        if schema == "public" or connection.vendor != "postgresql":
            self.stdout.write("Banco sem schema isolado (DB_SCHEMA=public ou sem DATABASE_URL): nada a fazer.")
            return
        with connection.cursor() as c:
            if opcoes["rls"]:
                self.proteger(c, schema)
            else:
                self.criar(c, schema)

    def criar(self, c, schema):
        c.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema}"')
        c.execute("SELECT current_schema()")
        atual = c.fetchone()[0]
        if atual != schema:
            raise CommandError(f"As conexões não estão no schema {schema} (estão em {atual}). Use o pooler em modo "
                               "sessão (porta 5432) e tire options da DATABASE_URL.")
        c.execute("SELECT n.nspname FROM pg_extension e JOIN pg_namespace n ON n.oid = e.extnamespace "
                  "WHERE e.extname = 'unaccent'")
        linha = c.fetchone()
        if linha is None:
            c.execute("SELECT 1 FROM pg_namespace WHERE nspname = %s", [SCHEMA_EXTENSOES])
            destino = SCHEMA_EXTENSOES if c.fetchone() else schema
            c.execute(f'CREATE EXTENSION IF NOT EXISTS unaccent SCHEMA "{destino}"')
            self.stdout.write(f"Extensão unaccent criada em {destino}.")
        elif linha[0] not in (schema, SCHEMA_EXTENSOES):
            raise CommandError(f"A extensão unaccent está no schema {linha[0]}, fora do alcance deste sistema "
                               f"({schema}, {SCHEMA_EXTENSOES}). No SQL Editor do Supabase, rode: "
                               f"ALTER EXTENSION unaccent SET SCHEMA {SCHEMA_EXTENSOES};")
        c.execute("SELECT count(*) FROM pg_tables WHERE schemaname = %s", [schema])
        self.stdout.write(self.style.SUCCESS(f"Schema {schema} pronto ({c.fetchone()[0]} tabelas)."))

    def proteger(self, c, schema):
        c.execute("SELECT tablename FROM pg_tables WHERE schemaname = %s AND NOT rowsecurity", [schema])
        tabelas = [t for (t,) in c.fetchall()]
        for tabela in tabelas:
            c.execute(f'ALTER TABLE "{schema}"."{tabela}" ENABLE ROW LEVEL SECURITY')
        c.execute("SELECT rolname FROM pg_roles WHERE rolname = ANY(%s)", [list(PAPEIS_DA_API)])
        papeis = ", ".join(p for (p,) in c.fetchall())
        if papeis:
            c.execute(f'REVOKE ALL ON ALL TABLES IN SCHEMA "{schema}" FROM {papeis}')
            c.execute(f'REVOKE ALL ON ALL SEQUENCES IN SCHEMA "{schema}" FROM {papeis}')
            c.execute(f'REVOKE ALL ON SCHEMA "{schema}" FROM {papeis}')
        self.stdout.write(self.style.SUCCESS(
            f"RLS ligado em {len(tabelas)} tabela(s) nova(s) de {schema}"
            + (f"; acesso de {papeis} retirado." if papeis else ".")))
