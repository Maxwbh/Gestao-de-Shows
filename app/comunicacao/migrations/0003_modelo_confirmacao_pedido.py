from django.db import migrations

CORPO = """Olá, {nome}.

Seu ingresso para {evento} está pronto.

Sessão: {sessao}
Abertura dos portões: {abertura}
Local: {local}
Tipo: {tipo}
Código do ingresso: {codigo}

Abra o ingresso pelo link abaixo antes de ir ao evento. O PDF vai anexo, para imprimir ou abrir sem internet.
{link_ingresso}
{aviso_meia}
Pedido #{pedido}. Dúvidas? Responda este e-mail.
"""


def criar(apps, schema_editor):
    ModeloEmail = apps.get_model("comunicacao", "ModeloEmail")
    ModeloEmail.objects.get_or_create(
        codigo="confirmacao_pedido",
        defaults={"nome": "Confirmação do pedido com ingresso", "assunto": "Seu ingresso: {evento} · {sessao}",
                  "corpo": CORPO, "corpo_padrao": CORPO, "sistema": True},
    )


class Migration(migrations.Migration):
    dependencies = [("comunicacao", "0002_initial")]
    operations = [migrations.RunPython(criar, migrations.RunPython.noop)]
