#!/usr/bin/env python3
"""Gera os diagramas UML de classes (PlantUML) a partir dos modelos Django.

Saída: docs/planejamento/uml/puml/classes-*.puml
Lê os modelos de app/. Uso (na raiz do repositório): python docs/planejamento/modelo-de-dados/gerar_uml_classes.py
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.test")
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "app"))

import django  # noqa: E402

django.setup()

from django.apps import apps  # noqa: E402
from django.db import models  # noqa: E402

SAIDA = Path(__file__).parent.parent / "uml" / "puml"
APPS = [
    "contas", "configuracoes", "cadastros", "eventos", "ingressos", "kits", "cupons",
    "pedidos", "pagamentos", "financeiro", "portaria", "comunicacao", "privacidade",
]
DOMINIOS = {
    "contas": ("Contas e configurações", ["contas", "configuracoes"]),
    "evento": ("Evento, sessões e ingressos", ["cadastros", "eventos", "ingressos"]),
    "kits-cupons": ("Kits e cupons", ["kits", "cupons"]),
    "pedidos": ("Pedidos, pagamentos e reembolsos", ["pedidos", "pagamentos", "financeiro"]),
    "portaria": ("Portaria", ["portaria"]),
    "comunicacao-lgpd": ("Comunicação, auditoria e LGPD", ["comunicacao", "privacidade"]),
}
TIPOS = {
    "BigAutoField": "Long", "PositiveBigIntegerField": "Long", "IntegerField": "Integer",
    "PositiveIntegerField": "Integer", "PositiveSmallIntegerField": "Integer", "CharField": "String",
    "SlugField": "String", "EmailField": "Email", "URLField": "URL", "TextField": "Texto",
    "TextoCifrado": "TextoCifrado", "BooleanField": "Boolean", "DateTimeField": "DataHora", "DateField": "Data",
    "DecimalField": "Decimal", "Dinheiro": "Dinheiro", "Percentual": "Percentual", "JSONField": "JSON",
    "FileField": "Arquivo", "ImageField": "Imagem", "GenericIPAddressField": "IP",
}
# Operações de negócio de cada classe (serviços que a aplicação implementa).
OPERACOES = {
    "Usuario": ["confirmarEmail()", "bloquearPorTentativas()"],
    "MembroEquipe": ["suspender()", "reativar()", "mudarPerfil(perfil)"],
    "ConviteEquipe": ["reenviar()", "cancelar()", "aceitar(usuario)"],
    "ContaRecebimento": ["testarConexao()", "salvarCredenciais(clientId, secret, certificado)"],
    "Evento": ["publicar()", "adiar(sessoes, motivo, prazo)", "cancelar(motivo)", "checklist(): Pendencias"],
    "Sessao": ["reservarLugares(n): Boolean", "liberarLugares(n)", "disponiveis(): Integer", "evento(): Evento", "local(): Local"],
    "JanelaVenda": ["abrir()", "fechar()", "estaAberta(agora): Boolean", "podeAbrir(): Motivo"],
    "VersaoTextoLegal": ["publicar()", "criarRascunho()"],
    "TipoIngresso": ["precoMeia(): Dinheiro", "duplicar()"],
    "EstoqueSessao": ["reservar(n, meias): Boolean", "liberar(n, meias)"],
    "Kit": ["reservar(n): Boolean", "editar(nome)", "pausar()", "duplicar()"],
    "ItemKit": ["definirDesconto(valor)"],
    "Cupom": ["validarPara(item): Motivo", "aplicar(item): UsoCupom", "reservarUso(): Boolean", "devolverUso()", "pausar()",
              "regerar(motivo): Cupom", "esgotado(): Boolean"],
    "UsoCupom": ["confirmar()", "devolver()"],
    "FaixaCupom": ["temVaga(): Boolean"],
    "Carrinho": ["adicionar(sessao, tipo, entrada)", "aplicarCupom(item, codigo)", "conferirDisponibilidade()"],
    "Pedido": ["iniciarPagamento(expiraEm): Boolean", "confirmarPagamento(): Boolean", "confirmarGratuito(): Boolean",
               "expirar(agora): Boolean", "registrarPagoAposExpirar(): Boolean", "solicitarReembolso(itens)"],
    "ItemPedido": ["cancelar()"],
    "Ingresso": ["emitir()", "reprocessar()", "validarQr(token): Boolean"],
    "Cobranca": ["gerarPix(pedido): Cobranca", "criarNaCobrancaApi(txid)", "cancelar()"],
    "AvisoPagamento": ["processar(chaveEvento, txid, valor): Resultado"],
    "Reembolso": ["aprovar()", "recusar(motivo)", "processar()", "concluirNoBanco(comprovante)"],
    "AcessoPortaria": ["revogar()", "valido(agora): Boolean"],
    "Entrada": ["registrar(ingresso, leitor, operador, origem)"],
    "ModeloEmail": ["renderizar(variaveis)", "restaurarPadrao()", "enviarTeste(usuario)"],
    "EnvioEmail": ["reenviar()"],
    "SolicitacaoPrivacidade": ["confirmarIdentidade()", "gerarExportacao()", "encerrar(resultado)"],
}


def tipo(campo):
    return TIPOS.get(type(campo).__name__, type(campo).__name__)


def classe(m):
    linhas = [f'class {m.__name__} {{']
    enums = []
    for f in m._meta.local_fields:
        if f.is_relation or f.name in ("criado_em", "atualizado_em", "password", "last_login", "is_superuser"):
            continue
        if f.primary_key:
            linhas.append(f"  {{static}} id : {tipo(f)}")
            continue
        t = tipo(f)
        if f.choices:
            nome_enum = f"{m.__name__}{''.join(p.capitalize() for p in f.name.split('_'))}"
            enums.append((nome_enum, [str(v) for v, _ in f.choices]))
            t = nome_enum
        opc = "[0..1]" if f.null else ""
        unico = " {unique}" if getattr(f, "unique", False) else ""
        linhas.append(f"  {f.name} : {t}{opc}{unico}")
    ops = OPERACOES.get(m.__name__, [])
    if ops:
        linhas.append("  --")
        linhas.extend(f"  + {op}" for op in ops)
    linhas.append("}")
    for nome, valores in enums:
        if len(valores) > 1:
            linhas.append(f"enum {nome} {{")
            linhas.extend(f"  {v}" for v in valores)
            linhas.append("}")
            linhas.append(f"{m.__name__} ..> {nome}")
    return linhas


def associacoes(conjunto):
    linhas = []
    for m in conjunto:
        for f in m._meta.local_fields:
            if not f.is_relation or f.related_model is None or f.related_model._meta.app_label not in APPS:
                continue
            alvo = f.related_model.__name__
            mult_alvo = "0..1" if f.null else "1"
            mult_origem = "0..1" if isinstance(f, models.OneToOneField) else "*"
            seta = "*--" if f.remote_field.on_delete is models.CASCADE else "--"
            if seta == "*--":
                linhas.append(f'{alvo} "{mult_alvo}" *-- "{mult_origem}" {m.__name__} : {f.name}')
            else:
                linhas.append(f'{m.__name__} "{mult_origem}" --> "{mult_alvo}" {alvo} : {f.name}')
        for f in m._meta.local_many_to_many:
            if f.related_model._meta.app_label in APPS:
                linhas.append(f'{m.__name__} "*" --> "*" {f.related_model.__name__} : {f.name}')
    return linhas


def diagrama(chave, titulo, labels):
    proprios = [m for label in labels for m in apps.get_app_config(label).get_models()]
    nomes = {m.__name__ for m in proprios}
    externos = set()
    for m in proprios:
        for f in list(m._meta.local_fields) + list(m._meta.local_many_to_many):
            if f.is_relation and f.related_model is not None and f.related_model._meta.app_label in APPS:
                if f.related_model.__name__ not in nomes:
                    externos.add((f.related_model._meta.app_label, f.related_model.__name__))
    saida = [
        f"@startuml classes-{chave}",
        "!include estilo.iuml",
        f"title Diagrama de classes — {titulo}",
        "hide empty members",
    ]
    for label in labels:
        saida.append(f'package "{label}" {{')
        for m in apps.get_app_config(label).get_models():
            saida.extend("  " + linha for linha in classe(m))
        saida.append("}")
    for app, nome in sorted(externos):
        saida.append(f'class {nome} <<{app}>> #F4F7FC')
    saida.extend(associacoes(proprios))
    saida.append("@enduml")
    (SAIDA / f"classes-{chave}.puml").write_text("\n".join(saida) + "\n", encoding="utf-8")


def visao_geral():
    saida = ["@startuml classes-pacotes", "!include estilo.iuml", "title Diagrama de pacotes — Módulos e dependências"]
    deps = set()
    for label in APPS:
        for m in apps.get_app_config(label).get_models():
            for f in list(m._meta.local_fields) + list(m._meta.local_many_to_many):
                if f.is_relation and f.related_model is not None:
                    alvo = f.related_model._meta.app_label
                    if alvo in APPS and alvo != label:
                        deps.add((label, alvo))
    saida.append("hide members")
    saida.append("hide circle")
    for label in APPS:
        saida.append(f"package {label} {{")
        saida.extend(f"  class {m.__name__}" for m in apps.get_app_config(label).get_models())
        saida.append("}")
    saida.extend(f"{a} ..> {b}" for a, b in sorted(deps))
    saida.append("@enduml")
    (SAIDA / "classes-pacotes.puml").write_text("\n".join(saida) + "\n", encoding="utf-8")


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    visao_geral()
    for chave, (titulo, labels) in DOMINIOS.items():
        diagrama(chave, titulo, labels)
    print(f"{len(DOMINIOS) + 1} diagramas de classes")


if __name__ == "__main__":
    main()
