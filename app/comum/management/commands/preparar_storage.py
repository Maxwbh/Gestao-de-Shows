"""Cria o bucket privado do Supabase Storage, se faltar (homologação no Render).

Uso: python manage.py preparar_storage. Sem SUPABASE_URL e SUPABASE_SERVICE_ROLE_KEY, não faz nada.
"""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from comum.armazenamento import ErroStorage, SupabaseStorage


class Command(BaseCommand):
    help = "Cria o bucket privado do Supabase Storage, se faltar."

    def handle(self, *args, **opcoes):
        if not (settings.SUPABASE_URL and settings.SUPABASE_SERVICE_ROLE_KEY):
            self.stdout.write("Storage do Supabase não configurado: os arquivos ficam no disco.")
            return
        try:
            situacao = SupabaseStorage().garantir_bucket()
        except ErroStorage as erro:
            raise CommandError(str(erro)) from erro
        self.stdout.write(f"Bucket {settings.SUPABASE_STORAGE_BUCKET} (privado): {situacao}.")
