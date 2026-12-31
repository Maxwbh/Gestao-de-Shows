"""Regra da Lei Rouanet (IN MinC nº 29/2026, art. 41 a 44 e 69) pré-carregada e editável (HU-190).

Valores lidos no texto oficial (docs/planejamento/incentivo-a-cultura.md). Não é parecer jurídico:
a tela pede para conferir no texto oficial antes de usar.
"""
from decimal import Decimal

from django.db import migrations

from comum.models import normalizar

COTAS = [
    # chave, nome, tipo, limite, %, preço máximo, sobra para
    ("patrocinador", "Patrocinadores", "gratuita", "maximo", "10", None, "social"),
    ("proponente", "Proponente", "gratuita", "maximo", "10", None, "social"),
    ("social", "Social ou educativa", "gratuita", "minimo", "10", None, ""),
    ("popular", "Preço popular", "preco_maximo", "minimo", "20", "50.00", ""),
]
CREDITO = ("Este projeto é realizado com recursos da Lei Federal de Incentivo à Cultura (Lei Rouanet), "
           "do Ministério da Cultura e do Governo Federal.")


def criar(apps, schema_editor):
    Regra = apps.get_model("incentivo", "RegraIncentivo")
    Cota = apps.get_model("incentivo", "CotaIncentivo")
    Marca = apps.get_model("incentivo", "MarcaIncentivo")
    TipoEntrada = apps.get_model("cadastros", "TipoEntrada")
    nome = "Lei Rouanet (IN MinC nº 29/2026)"
    if Regra.objects.filter(nome_normalizado=normalizar(nome)).exists():
        return
    estudante = TipoEntrada.objects.filter(nome_normalizado=normalizar("Meia-entrada estudante")).first()
    regra = Regra.objects.create(
        nome=nome, nome_normalizado=normalizar(nome), orgao="Ministério da Cultura", norma="IN MinC nº 29/2026",
        preco_medio_inteiro_max=Decimal("250.00"), valor_por_pessoa_max=Decimal("300.00"),
        meia_estudante_min=Decimal("40"), tipo_meia_estudante=estudante, acoes_formativas_pct=Decimal("10"),
        acoes_formativas_min=20, acoes_formativas_max=500, prazo_prestacao_dias=60, guarda_anos=5,
        texto_credito=CREDITO, exige_classificacao=True,
    )
    criadas = {}
    for ordem, (chave, nome_cota, tipo, limite, pct, preco, _) in enumerate(COTAS):
        criadas[chave] = Cota.objects.create(regra=regra, chave=chave, nome=nome_cota, tipo=tipo, limite=limite,
                                             percentual=Decimal(pct), preco_maximo=Decimal(preco) if preco else None,
                                             ordem=ordem)
    for chave, *_, sobra in COTAS:
        if sobra:
            Cota.objects.filter(pk=criadas[chave].pk).update(sobra_para=criadas[sobra])
    for ordem, marca in enumerate(["Lei Rouanet", "Ministério da Cultura", "Governo Federal"]):
        Marca.objects.create(regra=regra, nome=marca, ordem=ordem)


class Migration(migrations.Migration):
    dependencies = [("incentivo", "0001_initial"), ("cadastros", "0004_tipos_de_entrada_iniciais")]
    operations = [migrations.RunPython(criar, migrations.RunPython.noop)]
