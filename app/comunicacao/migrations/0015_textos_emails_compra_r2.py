"""Textos e assuntos padrão dos e-mails de compra (2ª revisão, 29/12/2026).

Só troca o modelo que ainda está com o texto padrão antigo; o que a produtora editou fica como está.
"""
from django.db import migrations

TEXTOS = {
    "confirmacao_pedido": {
        "antigo": {
            "assunto": "Ingresso de {primeiro_nome} · {evento} · {sessao}",
            "corpo": "Olá, {nome}.\n\nSeu ingresso para {evento} está pronto.\n\nSessão: {sessao}\nAbertura dos portões: {abertura}\nLocal: {local}\n\nAbrir ingresso: {link_ingresso}\n\nTipo: {tipo}\nCódigo do ingresso: {codigo}\nO PDF vai anexo, para imprimir ou abrir sem internet. O link é pessoal: não compartilhe.\n{carteira}{adicionar_agenda}{aviso_meia}{aviso_conta}\nPedido #{pedido}. {contato}\n"
        },
        "novo": {
            "assunto": "Ingresso de {nome_curto} · {quando_curto} · #{pedido}",
            "corpo": "Olá, {nome}.\n\nAbrir meu ingresso: {link_ingresso}\nO link é pessoal. Para usar o ingresso sem internet, salve o PDF anexo.\n\nEvento: {evento}\nSessão: {sessao}\nAbertura dos portões: {abertura}\nLocal: {local}\nTipo: {tipo}\nCódigo do ingresso: {codigo}\n{carteira}{adicionar_agenda}{aviso_meia}{aviso_conta}\nPedido #{pedido}. {contato}\n"
        }
    },
    "aguardando_pagamento": {
        "antigo": {
            "assunto": "Pedido #{pedido}: falta pagar",
            "corpo": "Olá, {nome}.\n\nSeu pedido #{pedido} ({compra}) aguarda o pagamento até {validade}.\n\nPara pagar ou ver o Pix de novo: {link}\n\n{depois}\n"
        },
        "novo": {
            "assunto": "Pagamento pendente · {itens_curto} · #{pedido}",
            "corpo": "Olá, {nome}. Aguardamos a confirmação do pagamento.\n\nPague até: {validade}\nTotal do pedido: {total}\n\n{itens}\n\nConsultar pagamento: {link}\n\nSe você já pagou, confira o pedido antes de fazer outro pagamento.\n\n{depois}\n\n{contato}\n"
        }
    },
    "pix_expirado": {
        "antigo": {
            "assunto": "Pedido #{pedido}: o Pix expirou",
            "corpo": "Olá, {nome}.\n\nO Pix do pedido #{pedido} ({compra}) expirou sem confirmação do pagamento. Nada foi cobrado.\n\n{proximo}\n{link}\n\nSe o valor saiu da sua conta, confira o pedido pelo link antes de fazer outra compra.\n"
        },
        "novo": {
            "assunto": "Prazo do Pix encerrado · #{pedido}",
            "corpo": "Olá, {nome}. O prazo do Pix terminou e ainda não recebemos a confirmação do pagamento.\n\n{itens}\n\nTotal do pedido: {total}\n\nO valor saiu da sua conta? Confira o pedido antes de tentar pagar de novo. Pagamento que chega depois do prazo não se perde: se ainda houver lugar, a compra é concluída e você recebe por e-mail; se não houver, o valor é devolvido.\n\nConsultar pedido: {link}\n\n{proximo}\n\n{contato}\n"
        }
    },
    "cupons_kit": {
        "antigo": {
            "assunto": "{evento}: seus cupons do {kit}",
            "corpo": "Olá, {nome}.\n\n{pagamento}\n\nSeus cupons do {kit} ({evento}):\n{cupons}\n\nCada uso vale 1 ingresso Inteira, em qualquer sessão, na compra do ingresso. Você pode usar em uma ou várias compras e passar o código para outras pessoas, que usam com a própria conta. {abertura}\n\nSeus kits e o saldo de cada cupom: {meus_kits}\n"
        },
        "novo": {
            "assunto": "Kit confirmado · {seus_cupons} · #{pedido}",
            "corpo": "Olá, {nome}. {pagamento}\n\n{abertura}\n\n{cupons}\n\nCada uso vale 1 ingresso Inteira, em qualquer sessão; você pode dividir os usos entre compras. Para compartilhar, envie apenas o código: a outra pessoa usa com a própria conta.\n\nVer saldo em Meus kits: {meus_kits}\n\n{contato}\n"
        }
    },
    "resumo_pedido": {
        "antigo": {
            "assunto": "Pedido #{pedido} confirmado · {compra}",
            "corpo": "Olá, {nome}.\n\nSua compra foi confirmada.\n\n{sessoes}\n\nTotal do pedido: {total}\n\nCada ingresso vai ao e-mail informado para o participante. No pedido você vê o envio de cada um e pode pedir o reenvio: {link}\n\nPedido #{pedido}. {contato}\n"
        },
        "novo": {
            "assunto": "Compra confirmada · {itens_curto} · #{pedido}",
            "corpo": "Olá, {nome}. Sua compra foi confirmada.\n\n{sessoes}\n\nTotal do pedido: {total}\n\nCada ingresso vai ao e-mail informado para o participante. No pedido você confere o envio de cada um ou pede o reenvio.\n\nVer meu pedido: {link}\n\n{contato}\n"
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
    dependencies = [("comunicacao", "0014_textos_emails_compra")]
    operations = [migrations.RunPython(atualizar, migrations.RunPython.noop)]
