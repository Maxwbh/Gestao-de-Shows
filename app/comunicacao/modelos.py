"""Catálogo dos modelos de e-mail (HU-173): texto padrão, variáveis de cada tipo, exemplo e quando é enviado.

O texto padrão de cada e-mail mora no módulo que o envia (pedidos, kits, reembolsos…); aqui ele é só
reunido, para a tela de modelos, para "Restaurar texto padrão" e para conferir as variáveis.
Os modelos de sistema são editados, nunca excluídos. Os personalizados servem às comunicações
agendadas do evento (HU-091) e podem ser excluídos enquanto nenhuma comunicação os usa.
"""
import re

from django.db import transaction

from comum import email_html
from contas.equipe import auditar

from .models import ComunicacaoAgendada, ModeloEmail

C = ModeloEmail.Codigo
VARIAVEL = re.compile(r"\{([a-z_]+)\}")
CHAVES = re.compile(r"\{([^{}\n]{0,40})\}")  # qualquer coisa entre chaves, para achar {Nome} e { nome } também

VARIAVEIS = {
    "nome": ("Nome de quem recebe", "Maria Souza"),
    "evento": ("Nome do evento", "Festival Expressar 2026"),
    "data": ("Data e hora da sessão", "20/03/2027 16:30"),
    "sessao": ("Data e hora da sessão", "20/03/2027 16:30"),
    "sessoes": ("Lista das sessões (data · local)", "- 20/03/2027 16:30 · Teatro Unifemm"),
    "local": ("Local da sessão, com endereço", "Teatro Unifemm — Av. Marechal Castelo Branco, 2765, Sete Lagoas/MG"),
    "abertura": ("Horário de abertura dos portões", "15:30"),
    "tipo": ("Tipo de entrada", "Inteira"),
    "codigo": ("Código do ingresso ou do cupom", "K7P2QX"),
    "pedido": ("Número do pedido", "100245"),
    "link_ingresso": ("Link do ingresso do participante", "https://ingressos.exemplo/ingresso/K7P2QX/"),
    "aviso_meia": ("Lembrete do documento da meia-entrada (vazio se não for meia)", "\nLeve o documento que comprova a meia-entrada.\n"),
    "aviso_conta": ("Convite para criar conta ou entrar e ver o ingresso no site (vazio para o comprador)",
                    "\nCrie sua conta com este e-mail para ver o ingresso no site:\nhttps://ingressos.exemplo/criar-conta/\n"),
    "adicionar_agenda": ("Aviso do convite da agenda (.ics anexo, sem o link pessoal)",
                         "\nPara adicionar a sessão ao calendário, abra o arquivo agenda.ics anexo.\n"),
    "carteira": ("Links da Carteira do Google e da Apple Wallet (vazio se a carteira não estiver configurada)",
                 "\nGuarde o ingresso no celular:\nAdicionar à Carteira do Google: https://pay.google.com/…\n"),
    "link": ("Link da página (evento, compra ou Meus ingressos)", "https://ingressos.exemplo/e/festival-expressar-2026/"),
    "kit": ("Nome do kit", "Kit Família"),
    "cupons": ("Cupons e usos", "- KITFAM01: 100% · 5 usos"),
    "cupons_restantes": ("Usos que ainda restam", "3"),
    "compra": ("O que o pedido compra (ingressos por evento, ou o kit) e o total",
               "5 ingressos · Mostra de Dança (3) e Festival Expressar 2026 (2) · R$ 120,00"),
    "depois": ("O que acontece depois do prazo de pagamento", "Depois desse horário, o pedido é cancelado e o kit volta à venda."),
    "pagamento": ("Confirmação do pagamento do kit, com o valor", "Recebemos R$ 250,00 pelo Kit Família (Festival Expressar 2026)."),
    "meus_kits": ("Link de Meus kits", "https://ingressos.exemplo/meus-kits/"),
    "primeiro_nome": ("Primeiro nome do participante (com o número, se repetir na mesma sessão)", "Ana"),
    "total": ("Total do pedido", "R$ 120,00"),
    "contato": ("Contato da produtora (e-mail e telefone do cadastro)",
                "Dúvidas? Entre em contato com a produtora: contato@expressar.test · (31) 3771-0000."),
    "proximo": ("O que fazer depois que o Pix expirou",
                "A reserva foi liberada. Se não houve débito, você pode tentar de novo pelo pedido, conforme a disponibilidade."),
    "itens_curto": ("Resumo curto do pedido, para o assunto", "5 ingressos"),
    "nome_curto": ("Nome do participante abreviado, para o assunto (com o número, se repetir na sessão)", "Ana S."),
    "quando_curto": ("Data e hora curtas da sessão, para o assunto", "20/03 às 16h30"),
    "seus_cupons": ("Quantidade de cupons do kit, para o assunto", "Seus 2 cupons"),
    "fim_vendas": ("Fim das vendas de ingressos", "19/03/2027 23:59"),
    "desconto": ("Desconto definido", "30%"),
    "motivo": ("Motivo informado pela produtora", "Reforma no palco do teatro."),
    "prazo": ("Último dia para pedir o reembolso", "27/03/2027"),
    "itens": ("O que foi cancelado", "2 ingressos"),
    "valor": ("Valor", "R$ 160,00"),
    "como": ("Como o dinheiro volta", "por Pix, na mesma conta que pagou"),
    "linha_digitavel": ("Linha digitável do boleto (Release 2)", "34191.79001 01043.510047 91020.150008 1 99990000016000"),
    "quem": ("Quem convidou", "Ana Ribeiro"),
    "perfil": ("Perfil e o que ele faz", "Portaria (check-in dos eventos liberados)"),
    "eventos": ("Eventos liberados", "todos os eventos"),
    "validade": ("Até quando vale (pagamento ou convite)", "22/12/2026 18:00"),
    "codigo_antigo": ("Código do cupom substituído", "KITFAM-A3F8L"),
    "usos": ("Usos do cupom novo", "3 usos"),
    "lei": ("Lei de incentivo do evento", "Lei Rouanet (IN MinC nº 29/2026)"),
    "projeto": ("Número do projeto incentivado", "Pronac 26-0042"),
    "dias": ("Dias até o fim do prazo", "15"),
    "parcela": ("Parcela do Pix Automático", "2/6"),
    "vencimento": ("Vencimento da parcela", "10/02/2027"),
}


def _padroes():
    """Textos padrão, buscados nos módulos que enviam cada e-mail."""
    from contas.equipe import MODELO_ACESSO
    from cupons.cortesias import MODELO as CORTESIA
    from eventos.situacao import MODELOS as SITUACAO
    from financeiro.reembolsos import MODELOS as REEMBOLSO
    from incentivo.relatorio import MODELO_PRAZO
    from kits.regerar import MODELO as REGERADO
    from kits.servicos import MODELO_CUPONS, MODELO_DEFINIDO
    from pedidos.emissao import MODELO_CONFIRMACAO, MODELO_RESUMO

    from .agendadas import MODELO_LEMBRETE
    from .avisos import MODELOS as AVISOS
    from .lembretes import (
        MODELO_AGUARDANDO,
        MODELO_DESCONTO_PENDENTE,
        MODELO_PARCELA_ATRASO,
        MODELO_PIX_EXPIRADO,
        MODELO_USOS_KIT,
    )

    return {
        C.CONFIRMACAO_PEDIDO: MODELO_CONFIRMACAO,
        C.RESUMO_PEDIDO: MODELO_RESUMO,
        C.AGUARDANDO_PAGAMENTO: MODELO_AGUARDANDO,
        C.PIX_EXPIRADO: MODELO_PIX_EXPIRADO,
        C.BOLETO_EMITIDO: {"nome": "Boleto emitido (Release 2)", "assunto": "Pedido #{pedido}: boleto",
                           "corpo": "Olá, {nome}.\n\nLinha digitável do boleto do pedido #{pedido}:\n{linha_digitavel}\n"},
        C.LEMBRETE_EVENTO: MODELO_LEMBRETE,
        C.EVENTO_ADIADO: SITUACAO["evento_adiado"],
        C.EVENTO_CANCELADO: SITUACAO["evento_cancelado"],
        C.REEMBOLSO_SOLICITADO: REEMBOLSO["solicitado"],
        C.REEMBOLSO_RECUSADO: REEMBOLSO["recusado"],
        C.REEMBOLSO_CONCLUIDO: REEMBOLSO["concluido"],
        C.CUPONS_DO_KIT: MODELO_CUPONS,
        C.DESCONTO_KIT_DEFINIDO: MODELO_DEFINIDO,
        C.CUPOM_REGERADO: REGERADO,
        C.DATA_LOCAL_DEFINIDOS: AVISOS[C.DATA_LOCAL_DEFINIDOS],
        C.VENDA_INGRESSOS_ABERTA: AVISOS[C.VENDA_INGRESSOS_ABERTA],
        C.LEMBRETE_USOS_KIT: MODELO_USOS_KIT,
        C.DESCONTO_PENDENTE: MODELO_DESCONTO_PENDENTE,
        C.PARCELA_EM_ATRASO: MODELO_PARCELA_ATRASO,
        C.CORTESIA: CORTESIA,
        C.CONVITE_EQUIPE: MODELO_ACESSO,
        C.PRAZO_PRESTACAO: MODELO_PRAZO,
    }


# Mesma variável com outro sentido em um e-mail: descrição e exemplo próprios (prévia do painel).
VARIAVEIS_PROPRIAS = {
    C.CUPONS_DO_KIT: {
        "abertura": ("Situação da venda de ingressos (aberta, ou quando abre)",
                     "A venda de ingressos abre em 01/03/2027 10:00. Avisaremos por e-mail quando você puder usar os cupons."),
        "cupons": ("Cada cupom com desconto, saldo e o link de compra (só quando já pode ser usado)",
                   "- KITFAM01: 100% de desconto na Inteira (gratuito) · 5 usos\n- KITFAM02: 20% de desconto na Inteira · 1 uso"),
        "link": ("Link do 1º cupom que já pode ser usado (ou Meus kits)", "https://ingressos.exemplo/meus-kits/"),
    },
    C.DESCONTO_PENDENTE: {
        "abertura": ("Abertura agendada da venda de ingressos", "01/03/2027 10:00"),
        "cupons": ("Kits e cupons com desconto a definir", "- Kit Expressar: cupom 2 com desconto a definir"),
        "dias": ("Dias até a abertura agendada", "7"),
        "link": ("Link da aba Kits do painel, com os descontos pendentes", "https://ingressos.exemplo/eventos/3/painel/kits/"),
    },
    C.RESUMO_PEDIDO: {
        "link": ("Link do pedido (com login)", "https://ingressos.exemplo/pedido/100245/"),
        "sessoes": ("Sessões do pedido por evento, com a quantidade",
                    "Mostra de Dança\n- 24/03/2027 20:00 · 2 ingressos\n- 25/03/2027 18:00 · 1 ingresso"),
    },
    C.PIX_EXPIRADO: {"link": ("Link do pedido, para conferir o pagamento", "https://ingressos.exemplo/pedido/100245/pagamento/"),
                     "itens": ("Uma linha por evento, com a quantidade", "- Mostra de Dança · 1 ingresso")},
    C.AGUARDANDO_PAGAMENTO: {"validade": ("Prazo do pagamento, com o fuso", "18/03/2027 14:20 (horário de Brasília)"),
                             "itens": ("Uma linha por evento (ou kit), com a quantidade",
                                       "- Recital Infantil · 2 ingressos\n- Mostra de Dança · 3 ingressos")},
}
# Sem estas o e-mail perde a razão de ser: o modelo não é salvo sem elas.
OBRIGATORIAS = {
    C.CONFIRMACAO_PEDIDO: ["link_ingresso"],
    C.RESUMO_PEDIDO: ["link"],
    C.CUPONS_DO_KIT: ["cupons"],
    C.AGUARDANDO_PAGAMENTO: ["link", "validade"],
    C.PIX_EXPIRADO: ["link"],
}


def _variavel(codigo, v):
    return VARIAVEIS_PROPRIAS.get(codigo, {}).get(v) or VARIAVEIS[v]


AGENDADA = ["nome", "evento", "data", "local", "link_ingresso", "pedido"]
VARIAVEIS_DO_TIPO = {
    C.CONFIRMACAO_PEDIDO: ["nome", "evento", "sessao", "abertura", "local", "tipo", "codigo", "pedido", "link_ingresso", "aviso_meia",
                           "aviso_conta", "adicionar_agenda", "carteira", "primeiro_nome",
                           "contato", "nome_curto", "quando_curto"],
    C.RESUMO_PEDIDO: ["nome", "pedido", "compra", "itens_curto", "sessoes", "total", "link", "contato"],
    C.AGUARDANDO_PAGAMENTO: ["nome", "evento", "pedido", "link", "validade", "compra", "itens", "itens_curto", "total",
                             "depois", "contato"],
    C.PIX_EXPIRADO: ["nome", "evento", "pedido", "link", "compra", "itens", "itens_curto", "total", "proximo", "contato"],
    C.BOLETO_EMITIDO: ["nome", "evento", "pedido", "linha_digitavel"],
    C.LEMBRETE_EVENTO: AGENDADA,
    C.EVENTO_ADIADO: ["nome", "evento", "motivo", "sessoes", "prazo", "link"],
    C.EVENTO_CANCELADO: ["nome", "evento", "motivo", "link"],
    C.REEMBOLSO_SOLICITADO: ["nome", "pedido", "itens", "valor"],
    C.REEMBOLSO_RECUSADO: ["nome", "pedido", "itens", "valor", "motivo", "link"],
    C.REEMBOLSO_CONCLUIDO: ["nome", "pedido", "itens", "valor", "como"],
    C.CUPONS_DO_KIT: ["nome", "evento", "kit", "cupons", "abertura", "link", "pagamento", "meus_kits", "pedido", "contato",
                      "seus_cupons"],
    C.DESCONTO_KIT_DEFINIDO: ["nome", "evento", "kit", "codigo", "desconto", "link"],
    C.CUPOM_REGERADO: ["nome", "evento", "kit", "codigo_antigo", "codigo", "desconto", "usos", "link"],
    C.DATA_LOCAL_DEFINIDOS: ["nome", "evento", "sessoes"],
    C.VENDA_INGRESSOS_ABERTA: ["nome", "evento", "sessoes", "cupons", "link"],
    C.LEMBRETE_USOS_KIT: ["nome", "evento", "cupons", "cupons_restantes", "fim_vendas", "link"],
    C.DESCONTO_PENDENTE: ["evento", "cupons", "abertura", "dias", "link"],
    C.PARCELA_EM_ATRASO: ["nome", "evento", "pedido", "parcela", "valor", "vencimento", "link"],
    C.CORTESIA: ["nome", "evento", "sessoes", "codigo", "link"],
    C.CONVITE_EQUIPE: ["nome", "quem", "perfil", "eventos", "link", "validade"],
    C.PRAZO_PRESTACAO: ["evento", "lei", "projeto", "prazo", "dias", "link"],
    C.PERSONALIZADO: AGENDADA,
}
QUANDO = {
    C.CONFIRMACAO_PEDIDO: "A cada ingresso emitido, para o participante.",
    C.RESUMO_PEDIDO: ("Ao comprador, depois da emissão: as sessões do pedido e o total, com o link do pedido "
                      "(sem os ingressos de terceiros)."),
    C.AGUARDANDO_PAGAMENTO: "Quando o Pix ou o link do cartão é gerado, com o link para voltar ao pagamento.",
    C.PIX_EXPIRADO: "Quando o pedido com Pix expira sem pagamento e os lugares voltam à venda.",
    C.BOLETO_EMITIDO: "Release 2 (boleto).",
    C.LEMBRETE_EVENTO: "Nas comunicações agendadas do evento (dias ou horas antes da sessão).",
    C.EVENTO_ADIADO: "Ao adiar o evento, para compradores e titulares de kit.",
    C.EVENTO_CANCELADO: "Ao cancelar o evento, para compradores e titulares de kit.",
    C.REEMBOLSO_SOLICITADO: "Cancelamento fora do prazo automático, que vai para análise.",
    C.REEMBOLSO_RECUSADO: "Quando a produtora recusa o cancelamento.",
    C.REEMBOLSO_CONCLUIDO: "Quando o reembolso é concluído.",
    C.CUPONS_DO_KIT: "Na compra do kit, com os códigos dos cupons.",
    C.DESCONTO_KIT_DEFINIDO: "Quando a produtora define o desconto a definir do kit.",
    C.CUPOM_REGERADO: "Quando a produtora substitui um cupom de kit vazado por um código novo, para o titular.",
    C.DATA_LOCAL_DEFINIDOS: "Quando o evento ganha a 1ª sessão, para os titulares de kit.",
    C.VENDA_INGRESSOS_ABERTA: "Na 1ª abertura da venda de ingressos, para os titulares de kit com usos.",
    C.LEMBRETE_USOS_KIT: "7 e 1 dia antes do fim das vendas de ingressos, para os titulares com usos.",
    C.DESCONTO_PENDENTE: ("7 e 1 dia antes da abertura agendada da venda de ingressos, para a produtora, enquanto "
                          "algum kit do evento tiver desconto a definir."),
    C.PARCELA_EM_ATRASO: "Quando uma parcela do Pix Automático do kit não é paga depois das tentativas do banco.",
    C.CORTESIA: "Ao emitir ou reenviar uma cortesia.",
    C.CONVITE_EQUIPE: "Ao cadastrar uma pessoa nova na equipe e em Enviar link de primeiro acesso, com o link para criar a senha.",
    C.PRAZO_PRESTACAO: "Antes do fim do prazo da prestação de contas do evento incentivado (padrão: 15 e 5 dias), para a produtora.",
    C.PERSONALIZADO: "Nas comunicações agendadas dos eventos que o escolherem.",
}


class ModeloRecusado(Exception):
    pass


def garantir_todos():
    """Cria os modelos de sistema que ainda não existem, com o texto padrão. Devolve a lista ordenada."""
    padroes = _padroes()
    for codigo, p in padroes.items():
        ModeloEmail.objects.get_or_create(codigo=codigo, defaults={**p, "corpo_padrao": p["corpo"], "sistema": True})
    ordem = {c: i for i, c in enumerate(padroes)}
    modelos = list(ModeloEmail.objects.all())
    return sorted(modelos, key=lambda m: (ordem.get(m.codigo, 99), m.nome.lower()))


def variaveis(modelo_ou_codigo):
    codigo = getattr(modelo_ou_codigo, "codigo", modelo_ou_codigo)
    return [(v, *_variavel(codigo, v)) for v in VARIAVEIS_DO_TIPO[codigo]]


def desconhecidas(codigo, *textos):
    validas = set(VARIAVEIS_DO_TIPO[codigo])
    vistas = []
    for t in textos:
        for v in VARIAVEL.findall(t or ""):
            if v not in validas and v not in vistas:
                vistas.append(v)
    return vistas


def onde_estao(codigo, assunto, corpo):
    """Trechos entre chaves que não são variáveis deste e-mail, com o lugar (plano de UX, B4)."""
    validas = set(VARIAVEIS_DO_TIPO[codigo])
    achados = []
    for trecho in CHAVES.findall(assunto or ""):
        if trecho not in validas:
            achados.append(f"no assunto: {{{trecho}}}")
    for n, linha in enumerate((corpo or "").splitlines(), start=1):
        for trecho in CHAVES.findall(linha):
            if trecho not in validas:
                achados.append(f"no texto, linha {n}: {{{trecho}}}")
    return achados


def preencher(texto, valores):
    for chave, valor in valores.items():
        texto = texto.replace("{" + chave + "}", str(valor))
    return texto


def exemplo(codigo):
    return {v: _variavel(codigo, v)[1] for v in VARIAVEIS_DO_TIPO[codigo]}


def validar(codigo, nome, assunto, corpo):
    erros = {}
    if not (nome or "").strip():
        erros["nome"] = "Informe o nome do modelo."
    if not (assunto or "").strip():
        erros["assunto"] = "Informe o assunto."
    if not (corpo or "").strip():
        erros["corpo"] = "Escreva o texto do e-mail."
    estranhas = onde_estao(codigo, assunto, corpo)
    if estranhas:
        erros["variaveis"] = ("Variáveis desconhecidas para este e-mail — " + "; ".join(estranhas)
                              + ". Use as da lista ao lado, em minúsculas e sem espaços, como {nome}.")
    return erros


def salvar(modelo, nome, assunto, corpo, usuario):
    erros = validar(modelo.codigo, nome, assunto, corpo)
    # Só ao salvar (o e-mail de teste de um rascunho pode sair sem elas).
    faltam = [v for v in OBRIGATORIAS.get(modelo.codigo, []) if "{" + v + "}" not in f"{assunto or ''}{corpo or ''}"]
    if faltam and not erros.get("corpo"):
        erros["obrigatorias"] = ("Este e-mail precisa de " + ", ".join("{" + v + "}" for v in faltam)
                                 + ": sem isso quem recebe não tem como seguir. Inclua no texto.")
    if erros:
        return erros
    antes = {"assunto": modelo.assunto, "corpo": modelo.corpo}
    if not modelo.sistema:
        modelo.nome = nome.strip()[:120]
    modelo.assunto, modelo.corpo = assunto.strip()[:200], corpo.strip() + "\n"
    modelo.save()
    auditar(usuario, "email.modelo_salvar", "modelo_email", modelo.pk, depois={"assunto": modelo.assunto},
            antes={"assunto": antes["assunto"]})
    return {}


def editado(modelo):
    """Modelo do sistema com texto diferente do padrão."""
    if not modelo.sistema:
        return False
    p = _padroes()[modelo.codigo]
    return (modelo.corpo.strip(), modelo.assunto) != (p["corpo"].strip(), p["assunto"])


def restaurar(modelo, usuario):
    if not modelo.sistema:
        raise ModeloRecusado("Só os modelos do sistema têm texto padrão.")
    p = _padroes()[modelo.codigo]
    modelo.assunto, modelo.corpo = p["assunto"], p["corpo"]
    modelo.save(update_fields=["assunto", "corpo", "atualizado_em"])
    auditar(usuario, "email.modelo_restaurar", "modelo_email", modelo.pk, depois={"assunto": modelo.assunto})


def criar_personalizado(usuario):
    p = _padroes()[C.LEMBRETE_EVENTO]
    modelo = ModeloEmail.objects.create(codigo=C.PERSONALIZADO, nome="Novo modelo", assunto=p["assunto"], corpo=p["corpo"])
    auditar(usuario, "email.modelo_criar", "modelo_email", modelo.pk, depois={"nome": modelo.nome})
    return modelo


def excluir(modelo, usuario):
    if modelo.sistema:
        raise ModeloRecusado("Modelos do sistema podem ser editados, mas não excluídos.")
    if ComunicacaoAgendada.objects.filter(modelo=modelo).exists():
        raise ModeloRecusado("Este modelo está em uma comunicação agendada. Troque o modelo lá antes de excluir.")
    with transaction.atomic():
        if modelo.envios.exists():
            raise ModeloRecusado("Este modelo já foi enviado e fica no log. Desative-o em vez de excluir.")
        auditar(usuario, "email.modelo_excluir", "modelo_email", modelo.pk, antes={"nome": modelo.nome})
        modelo.delete()


def enviar_teste(modelo, assunto, corpo, usuario):
    """Manda o texto em edição, com os dados de exemplo, só para quem está logado. Não entra no log de envios."""
    valores = {**exemplo(modelo.codigo), "nome": usuario.nome or usuario.email}
    email_html.mensagem("[Teste] " + preencher(assunto, valores)[:190], preencher(corpo, valores), to=[usuario.email]).send()
    auditar(usuario, "email.modelo_teste", "modelo_email", modelo.pk, depois={"para": usuario.email})
