"""Usuário com vários perfis e permissões por espetáculo (regra aprovada em 22/12/2026).

Preserva os acessos: o perfil antigo vira a lista de perfis, e os vínculos de Portaria e
Bilheteria viram permissões daquele perfil no espetáculo. Vínculos antigos de perfis de
sistema não davam acesso (abrangência Sistema) e não são copiados."""
import django.contrib.postgres.fields
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

OPERACIONAIS = {"portaria", "bilheteria"}


def copiar(apps, schema_editor):
    Membro = apps.get_model("contas", "MembroEquipe")
    Acesso = apps.get_model("contas", "AcessoEspetaculo")
    for m in Membro.objects.all():
        m.perfis = [m.perfil] if m.perfil else []
        m.save(update_fields=["perfis"])
        if m.perfil in OPERACIONAIS:
            Acesso.objects.bulk_create([Acesso(membro=m, evento=e, perfil=m.perfil) for e in m.eventos_permitidos.all()],
                                       ignore_conflicts=True)


def voltar(apps, schema_editor):
    Membro = apps.get_model("contas", "MembroEquipe")
    ordem = ["administrador", "produtor", "financeiro", "portaria", "bilheteria"]
    for m in Membro.objects.all():
        perfis = sorted(m.perfis, key=ordem.index)
        m.perfil = perfis[0] if perfis else "produtor"
        m.save(update_fields=["perfil"])
        m.eventos_permitidos.set([a.evento_id for a in m.acessos.filter(perfil=m.perfil)])


class Migration(migrations.Migration):

    dependencies = [
        ("contas", "0003_bilheteria"),
        ("eventos", "0006_sessao_cota_exclusiva"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="membroequipe",
            name="perfis",
            field=django.contrib.postgres.fields.ArrayField(
                base_field=models.CharField(choices=[("administrador", "Administrador"), ("produtor", "Produtor"),
                                                     ("financeiro", "Financeiro"), ("portaria", "Portaria"),
                                                     ("bilheteria", "Bilheteria")], max_length=20),
                default=list, size=None),
        ),
        migrations.AddField(
            model_name="membroequipe",
            name="telefone",
            field=models.CharField(blank=True, max_length=20),
        ),
        migrations.CreateModel(
            name="AcessoEspetaculo",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("criado_em", models.DateTimeField(auto_now_add=True)),
                ("atualizado_em", models.DateTimeField(auto_now=True)),
                ("perfil", models.CharField(choices=[("portaria", "Portaria"), ("bilheteria", "Bilheteria")], max_length=20)),
                ("concedido_por", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                                                    related_name="+", to=settings.AUTH_USER_MODEL)),
                ("evento", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="+", to="eventos.evento")),
                ("membro", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="acessos",
                                             to="contas.membroequipe")),
            ],
            options={"verbose_name": "acesso a espetáculo", "verbose_name_plural": "acessos a espetáculos"},
        ),
        migrations.AddConstraint(
            model_name="acessoespetaculo",
            constraint=models.UniqueConstraint(fields=("membro", "evento", "perfil"), name="acesso_espetaculo_unico"),
        ),
        migrations.RunPython(copiar, voltar),
        # Com default, desfazer a migração consegue recriar a coluna antes de copiar os perfis de volta.
        migrations.AlterField(model_name="membroequipe", name="perfil", field=models.CharField(
            choices=[("administrador", "Administrador"), ("produtor", "Produtor"), ("financeiro", "Financeiro"),
                     ("portaria", "Portaria"), ("bilheteria", "Bilheteria")], default="produtor", max_length=20)),
        migrations.RemoveField(model_name="membroequipe", name="eventos_permitidos"),
        migrations.RemoveField(model_name="membroequipe", name="perfil"),
    ]
