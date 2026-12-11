"""Tipos de entrada iniciais (HU-171). A Inteira é usada pelo sistema; as meias
são os exemplos de configuração da HU-171 e podem ser editadas ou inativadas
no cadastro de tipos de entrada."""
from django.db import migrations

TIPOS = [
    ("Inteira", dict(regra_preco="percentual", percentual_inteira=100)),
    ("Meia-entrada estudante", dict(
        regra_preco="percentual", percentual_inteira=50, eh_meia_entrada=True, grupo_com_direito="Estudantes",
        documentos_aceitos="Carteira de Identificação Estudantil (CIE) válida", conta_na_cota_meia=True,
        exige_conferencia_portaria=True)),
    ("Meia-entrada idoso (60+)", dict(
        regra_preco="percentual", percentual_inteira=50, eh_meia_entrada=True, grupo_com_direito="Pessoas com 60 anos ou mais",
        documentos_aceitos="Documento oficial com foto", conta_no_maximo_meias=False, exige_conferencia_portaria=True)),
    ("Meia-entrada PCD e acompanhante", dict(
        regra_preco="percentual", percentual_inteira=50, eh_meia_entrada=True,
        grupo_com_direito="Pessoas com deficiência e um acompanhante",
        documentos_aceitos="Comprovante do benefício de prestação continuada ou laudo", conta_na_cota_meia=True,
        exige_conferencia_portaria=True)),
    ("Meia ID Jovem", dict(
        regra_preco="percentual", percentual_inteira=50, eh_meia_entrada=True, grupo_com_direito="Jovens de 15 a 29 anos do ID Jovem",
        documentos_aceitos="ID Jovem válida", conta_na_cota_meia=True, exige_conferencia_portaria=True)),
]


def criar(apps, schema_editor):
    from comum.models import normalizar

    TipoEntrada = apps.get_model("cadastros", "TipoEntrada")
    for nome, campos in TIPOS:
        TipoEntrada.objects.get_or_create(nome_normalizado=normalizar(nome), defaults={"nome": nome, **campos})


class Migration(migrations.Migration):
    dependencies = [("cadastros", "0003_categoria_base")]

    operations = [migrations.RunPython(criar, migrations.RunPython.noop)]
