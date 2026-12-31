"""Selo curto do tipo de entrada na tela de participantes (Meia, 60+, PCD)."""
from django.db import migrations, models

ROTULOS = {
    "meia-entrada estudante": "Meia",
    "meia-entrada idoso (60+)": "60+",
    "meia-entrada pcd e acompanhante": "PCD",
    "meia id jovem": "ID Jovem",
}


def preencher(apps, schema_editor):
    TipoEntrada = apps.get_model("cadastros", "TipoEntrada")
    for nome, rotulo in ROTULOS.items():
        TipoEntrada.objects.filter(nome_normalizado=nome, rotulo_curto="").update(rotulo_curto=rotulo)


class Migration(migrations.Migration):
    dependencies = [("cadastros", "0004_tipos_de_entrada_iniciais")]

    operations = [
        migrations.AddField(
            model_name="tipoentrada",
            name="rotulo_curto",
            field=models.CharField(
                blank=True, help_text="Selo curto na compra (ex.: Meia, 60+, PCD). Vazio: usa o nome", max_length=12
            ),
        ),
        migrations.RunPython(preencher, migrations.RunPython.noop),
    ]
