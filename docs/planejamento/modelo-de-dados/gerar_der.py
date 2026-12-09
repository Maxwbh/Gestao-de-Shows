#!/usr/bin/env python3
"""Gera os DERs (Mermaid erDiagram) a partir dos modelos Django e grava no
README do modelo de dados, entre os marcadores <!-- der:NOME:inicio/fim -->.

Lê os modelos de app/. Uso (na raiz do repositório): python docs/planejamento/modelo-de-dados/gerar_der.py
"""
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.test")
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "app"))

import django  # noqa: E402

django.setup()

from django.apps import apps  # noqa: E402
from django.db import models  # noqa: E402

README = Path(__file__).parent / "README.md"
APPS = [
    "contas", "configuracoes", "cadastros", "eventos", "ingressos", "kits", "cupons",
    "pedidos", "pagamentos", "financeiro", "portaria", "comunicacao", "privacidade",
]
DOMINIOS = {
    "contas": ["contas", "configuracoes"],
    "evento": ["cadastros", "eventos", "ingressos"],
    "kits-cupons": ["kits", "cupons"],
    "pedidos": ["pedidos", "pagamentos", "financeiro"],
    "portaria": ["portaria"],
    "comunicacao-lgpd": ["comunicacao", "privacidade"],
}
TIPOS = {
    "AutoField": "int", "BigAutoField": "bigint", "BigIntegerField": "bigint", "PositiveBigIntegerField": "bigint",
    "IntegerField": "int", "PositiveIntegerField": "int", "PositiveSmallIntegerField": "smallint",
    "CharField": "varchar", "SlugField": "varchar", "EmailField": "varchar", "URLField": "varchar",
    "TextField": "text", "TextoCifrado": "text_cifrado", "BooleanField": "bool", "DateTimeField": "timestamptz",
    "DateField": "date", "DecimalField": "numeric", "Dinheiro": "numeric_12_2", "Percentual": "numeric_5_2",
    "JSONField": "jsonb", "FileField": "arquivo", "ImageField": "imagem", "GenericIPAddressField": "inet",
    "ForeignKey": "bigint", "OneToOneField": "bigint",
}


def modelos(app_labels):
    for label in app_labels:
        for m in apps.get_app_config(label).get_models():
            yield m


def tipo(campo):
    return TIPOS.get(type(campo).__name__, type(campo).__name__.lower())


def unicos(m):
    nomes = set()
    for c in m._meta.constraints:
        if isinstance(c, models.UniqueConstraint) and len(c.fields) == 1 and c.condition is None:
            nomes.add(c.fields[0])
    return nomes


def atributos(m):
    linhas = []
    uk = unicos(m)
    for f in m._meta.local_fields:
        if f.name in ("criado_em", "atualizado_em", "password", "last_login", "is_superuser"):
            continue
        marca = []
        if f.primary_key:
            marca.append("PK")
        if f.is_relation:
            marca.append("FK")
        if (getattr(f, "unique", False) and not f.primary_key) or f.name in uk:
            marca.append("UK")
        nome = f.name + ("_id" if f.is_relation else "")
        nota = ""
        if f.choices and not f.is_relation:
            valores = [str(v) for v, _ in f.choices][:6]
            nota = " ".join(valores) + (" …" if len(f.choices) > 6 else "")
        elif f.null and not f.primary_key:
            nota = "opcional"
        linha = f"        {tipo(f)} {nome}"
        if marca:
            linha += " " + ",".join(marca)
        if nota:
            linha += f' "{nota}"'
        linhas.append(linha)
    return linhas


# No DER geral, das ligações com Usuario só ficam as de negócio; as de "quem fez"
# (criado_por, operador, revogado_por…) aparecem só nos diagramas por domínio.
USUARIO_NO_GERAL = {"usuario", "comprador", "titular"}
# Fora do DER geral (aparecem nos diagramas por domínio): configuração de linha
# única, históricos, logs e tabelas de apoio.
FORA_DO_GERAL = {
    "Produtora", "RegrasVenda", "ContaRecebimento", "ConviteEquipe", "HistoricoStatusEvento", "AdiamentoSessao",
    "Carrinho", "ItemCarrinho", "AvisoPagamento", "ModeloEmail", "ComunicacaoAgendada", "EnvioEmail",
    "RegistroAuditoria", "Consentimento", "SolicitacaoPrivacidade", "HistoricoSolicitacao",
}


def relacoes(conjunto, resumido=False):
    linhas, pares = [], set()
    for m in conjunto:
        for f in m._meta.local_fields:
            if not f.is_relation:
                continue
            alvo = f.related_model
            if alvo is None or alvo._meta.app_label not in APPS:
                continue
            if resumido:
                if alvo.__name__ in FORA_DO_GERAL:
                    continue
                if alvo.__name__ == "Usuario" and f.name not in USUARIO_NO_GERAL:
                    continue
                if (alvo, m) in pares:
                    continue
                pares.add((alvo, m))
            if isinstance(f, models.OneToOneField):
                card = "|o--o|" if f.null else "||--o|"
            else:
                card = "|o--o{" if f.null else "||--o{"
            linhas.append(f'    {alvo.__name__} {card} {m.__name__} : "{f.name}"')
        for f in m._meta.local_many_to_many:
            alvo = f.related_model
            if alvo._meta.app_label not in APPS or (resumido and alvo.__name__ in FORA_DO_GERAL):
                continue
            linhas.append(f'    {m.__name__} }}o--o{{ {alvo.__name__} : "{f.name}"')
    return linhas


def diagrama(app_labels, com_atributos=True):
    proprios = list(modelos(app_labels))
    if not com_atributos:
        proprios = [m for m in proprios if m.__name__ not in FORA_DO_GERAL]
    saida = ["```mermaid", "erDiagram"]
    for m in proprios:
        if com_atributos:
            saida.append(f"    {m.__name__} {{")
            saida.extend(atributos(m))
            saida.append("    }")
        else:
            saida.append(f"    {m.__name__}")
    saida.extend(relacoes(proprios, resumido=not com_atributos))
    saida.append("```")
    return "\n".join(saida)


def substituir(texto, nome, conteudo):
    padrao = re.compile(rf"(<!-- der:{nome}:inicio -->)\n.*?(<!-- der:{nome}:fim -->)", re.S)
    if not padrao.search(texto):
        raise SystemExit(f"Marcador der:{nome} não encontrado no README")
    return padrao.sub(lambda m: m.group(1) + "\n" + conteudo + "\n" + m.group(2), texto)


def main():
    texto = README.read_text(encoding="utf-8")
    texto = substituir(texto, "geral", diagrama(APPS, com_atributos=False))
    for nome, labels in DOMINIOS.items():
        texto = substituir(texto, nome, diagrama(labels))
    README.write_text(texto, encoding="utf-8")
    total = len(list(modelos(APPS)))
    print(f"{total} entidades")


if __name__ == "__main__":
    main()
