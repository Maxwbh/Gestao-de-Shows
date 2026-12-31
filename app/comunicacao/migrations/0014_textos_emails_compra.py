"""Textos padrão novos dos e-mails de compra (revisão de 29/12/2026).

Só troca o modelo que ainda está com o texto padrão antigo; o que a produtora editou fica como está.
"""
from django.db import migrations

TEXTOS = {
    "confirmacao_pedido": {
        "antigo": {
            "assunto": "Seu ingresso: {evento} · {sessao}",
            "corpo": "Olá, {nome}.\n\nSeu ingresso para {evento} está pronto.\n\nSessão: {sessao}\nAbertura dos portões: {abertura}\nLocal: {local}\nTipo: {tipo}\nCódigo do ingresso: {codigo}\n\nAbra o ingresso pelo link abaixo antes de ir ao evento. O PDF vai anexo, para imprimir ou abrir sem internet.\n{link_ingresso}\n{carteira}{adicionar_agenda}{aviso_meia}{aviso_conta}\nPedido #{pedido}. Dúvidas? Responda este e-mail.\n"
        },
        "novo": {
            "assunto": "Ingresso de {primeiro_nome} · {evento} · {sessao}",
            "corpo": "Olá, {nome}.\n\nSeu ingresso para {evento} está pronto.\n\nSessão: {sessao}\nAbertura dos portões: {abertura}\nLocal: {local}\n\nAbrir ingresso: {link_ingresso}\n\nTipo: {tipo}\nCódigo do ingresso: {codigo}\nO PDF vai anexo, para imprimir ou abrir sem internet. O link é pessoal: não compartilhe.\n{carteira}{adicionar_agenda}{aviso_meia}{aviso_conta}\nPedido #{pedido}. {contato}\n"
        }
    },
    "aguardando_pagamento": {
        "antigo": {
            "assunto": "Pedido #{pedido}: falta pagar",
            "corpo": "Olá, {nome}.\n\nSeu pedido #{pedido} do {evento} está reservado e aguarda o pagamento até {validade}.\n\nPara pagar ou ver o Pix de novo: {link}\n\nDepois desse horário, os lugares voltam à venda.\n"
        },
        "novo": {
            "assunto": "Pedido #{pedido}: falta pagar",
            "corpo": "Olá, {nome}.\n\nSeu pedido #{pedido} ({compra}) aguarda o pagamento até {validade}.\n\nPara pagar ou ver o Pix de novo: {link}\n\n{depois}\n"
        }
    },
    "pix_expirado": {
        "antigo": {
            "assunto": "Pedido #{pedido}: o Pix expirou",
            "corpo": "Olá, {nome}.\n\nO Pix do pedido #{pedido} expirou sem pagamento e os lugares voltaram à venda. Nada foi cobrado.\n\nSe ainda quiser ir ao {evento}, faça uma nova compra: {link}\n"
        },
        "novo": {
            "assunto": "Pedido #{pedido}: o Pix expirou",
            "corpo": "Olá, {nome}.\n\nO Pix do pedido #{pedido} ({compra}) expirou sem confirmação do pagamento. Nada foi cobrado.\n\n{proximo}\n{link}\n\nSe o valor saiu da sua conta, confira o pedido pelo link antes de fazer outra compra.\n"
        }
    },
    "cupons_kit": {
        "antigo": {
            "assunto": "{evento}: seus cupons do {kit}",
            "corpo": "Olá, {nome}.\n\nSeus cupons do {kit} ({evento}):\n{cupons}\n\nCada uso vale 1 ingresso Inteira, em qualquer sessão, na compra do ingresso. Você pode usar em uma ou várias compras e passar o código para outras pessoas, que usam com a própria conta. {abertura}\n\nComprar com o cupom: {link}\n"
        },
        "novo": {
            "assunto": "{evento}: seus cupons do {kit}",
            "corpo": "Olá, {nome}.\n\n{pagamento}\n\nSeus cupons do {kit} ({evento}):\n{cupons}\n\nCada uso vale 1 ingresso Inteira, em qualquer sessão, na compra do ingresso. Você pode usar em uma ou várias compras e passar o código para outras pessoas, que usam com a própria conta. {abertura}\n\nSeus kits e o saldo de cada cupom: {meus_kits}\n"
        }
    }
}


def _igual(a, b):
    return (a or "").strip() == (b or "").strip()


def atualizar(apps, schema_editor):
    ModeloEmail = apps.get_model("comunicacao", "ModeloEmail")
    for codigo, t in TEXTOS.items():
        for m in ModeloEmail.objects.filter(codigo=codigo, sistema=True):
            mudou = []
            if _igual(m.corpo, t["antigo"]["corpo"]):
                m.corpo = t["novo"]["corpo"]
                mudou.append("corpo")
            if _igual(m.assunto, t["antigo"]["assunto"]):
                m.assunto = t["novo"]["assunto"]
                mudou.append("assunto")
            if _igual(m.corpo_padrao, t["antigo"]["corpo"]) or not m.corpo_padrao:
                m.corpo_padrao = t["novo"]["corpo"]
                mudou.append("corpo_padrao")
            if mudou:
                m.save(update_fields=mudou)


class Migration(migrations.Migration):
    dependencies = [("comunicacao", "0013_resumo_pedido")]
    operations = [migrations.RunPython(atualizar, migrations.RunPython.noop)]
