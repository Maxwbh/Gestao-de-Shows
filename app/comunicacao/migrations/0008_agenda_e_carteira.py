"""Confirmação do pedido com os links da agenda e da Carteira (HU-045, HU-064).

Troca o texto padrão; o texto em uso só muda se a produtora não o editou.
"""
from django.db import migrations

ANTES = """Olá, {nome}.

Seu ingresso para {evento} está pronto.

Sessão: {sessao}
Abertura dos portões: {abertura}
Local: {local}
Tipo: {tipo}
Código do ingresso: {codigo}

Abra o ingresso pelo link abaixo antes de ir ao evento. O PDF vai anexo, para imprimir ou abrir sem internet.
{link_ingresso}
{aviso_meia}{aviso_conta}
Pedido #{pedido}. Dúvidas? Responda este e-mail.
"""
DEPOIS = ANTES.replace("{link_ingresso}\n{aviso_meia}", "{link_ingresso}\n{carteira}{adicionar_agenda}{aviso_meia}")


def trocar(de, para):
    def aplicar(apps, schema_editor):
        ModeloEmail = apps.get_model("comunicacao", "ModeloEmail")
        for m in ModeloEmail.objects.filter(codigo="confirmacao_pedido"):
            if m.corpo == de:
                m.corpo = para
            m.corpo_padrao = para
            m.save(update_fields=["corpo", "corpo_padrao"])
    return aplicar


class Migration(migrations.Migration):
    dependencies = [("comunicacao", "0007_aviso_conta")]
    operations = [migrations.RunPython(trocar(ANTES, DEPOIS), trocar(DEPOIS, ANTES))]
