"""Cifra o token bapi_ gravado em texto claro antes da cifra em repouso (comum.cifra)."""
from django.db import migrations


def cifrar(apps, schema_editor):
    ContaRecebimento = apps.get_model("configuracoes", "ContaRecebimento")
    for conta in ContaRecebimento.objects.using(schema_editor.connection.alias).exclude(token_cobranca_api=""):
        # O campo histórico é o TextoCifrado: a leitura devolve o texto claro (legado ou já
        # cifrado) e a gravação cifra com a chave atual.
        ContaRecebimento.objects.filter(pk=conta.pk).update(token_cobranca_api=conta.token_cobranca_api)


class Migration(migrations.Migration):
    dependencies = [("configuracoes", "0003_sem_taxa_de_conveniencia")]
    operations = [migrations.RunPython(cifrar, migrations.RunPython.noop)]
