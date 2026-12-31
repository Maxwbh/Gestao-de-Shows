from django.db import migrations
from django.db.models import F


def preencher(apps, schema_editor):
    """Eventos publicados antes da regra, já com sessão, não disparam o aviso aos titulares de kit."""
    Evento = apps.get_model("eventos", "Evento")
    Sessao = apps.get_model("eventos", "Sessao")
    com_sessao = Sessao.objects.values("evento_local__evento_id")
    Evento.objects.filter(status="publicado", data_local_definidos_em__isnull=True, pk__in=com_sessao).update(
        data_local_definidos_em=F("publicado_em")
    )


class Migration(migrations.Migration):
    dependencies = [("eventos", "0002_data_local_definidos")]

    operations = [migrations.RunPython(preencher, migrations.RunPython.noop)]
