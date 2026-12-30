"""Categoria do tipo de entrada: define o ícone e o selo (padrão de ícones, revisão do usuário, 30/12/2026).

Os tipos que já existem são classificados uma vez pelo nome; daqui em diante a categoria é cadastrada.
"""
from django.db import migrations, models


def classificar(nome, regra, percentual, meia):
    n = nome.lower()
    for termos, categoria in ((("estudant",), "estudante"), (("id jovem", "jovem"), "id_jovem"), (("idoso", "60"), "idoso"),
                              (("acompanhante",), "pcd"), (("pcd", "deficien"), "pcd"), (("professor",), "professor"),
                              (("crianc", "criança"), "crianca"), (("cortesia",), "cortesia")):
        if any(t in n for t in termos):
            return categoria
    if regra == "percentual" and percentual == 100 and not meia:
        return "inteira"
    return "cortesia" if regra == "gratuito" else "meia"


def preencher(apps, schema_editor):
    TipoEntrada = apps.get_model("cadastros", "TipoEntrada")
    for t in TipoEntrada.objects.all():
        t.categoria = classificar(t.nome, t.regra_preco, t.percentual_inteira, t.eh_meia_entrada)
        if t.categoria != "meia":
            t.rotulo_curto = ""  # o selo agora vem da categoria
        t.save(update_fields=["categoria", "rotulo_curto"])


class Migration(migrations.Migration):
    dependencies = [("cadastros", "0005_tipoentrada_rotulo_curto")]

    operations = [
        migrations.AddField(
            model_name="tipoentrada",
            name="categoria",
            field=models.CharField(
                choices=[("inteira", "Inteira"), ("estudante", "Estudante"), ("id_jovem", "ID Jovem"), ("idoso", "60+"),
                         ("pcd", "PCD"), ("acompanhante", "Acompanhante"), ("professor", "Professor"), ("crianca", "Criança"),
                         ("meia", "Meia"), ("cortesia", "Cortesia")],
                default="meia", help_text="Ícone e selo na compra, na carteira e na portaria", max_length=12,
            ),
        ),
        migrations.AlterField(
            model_name="tipoentrada",
            name="rotulo_curto",
            field=models.CharField(blank=True, help_text="Selo das outras meias (categoria Meia). Vazio: Meia", max_length=12),
        ),
        migrations.RunPython(preencher, migrations.RunPython.noop),
    ]
