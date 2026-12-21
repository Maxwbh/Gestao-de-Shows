"""A instalação cria a categoria "Base", escolhida no assistente (HU-179, usuário, 09/12/2026)."""
from django.db import migrations


def criar_base(apps, schema_editor):
    Categoria = apps.get_model("cadastros", "CategoriaEvento")
    Categoria.objects.get_or_create(nome_normalizado="base", defaults={"nome": "Base"})


class Migration(migrations.Migration):
    dependencies = [("cadastros", "0002_initial")]

    operations = [migrations.RunPython(criar_base, migrations.RunPython.noop)]
