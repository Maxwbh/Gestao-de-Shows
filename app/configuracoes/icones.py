"""Catálogo de ícones do sistema: um ícone, um significado (padrão de interface M&S, como no Gestão de Contratos).

Fonte única para a página de componentes, o documento docs/aplicacao/padrao-de-icones.md e o teste
tests/test_icones.py. Os ícones são da Lucide (ISC), copiados para templates/icones/<nome>.html.
Cada linha: (nome do arquivo, uso, não usar para isto, observação).
"""

CATALOGO = [
    ("Ações", [
        ("menu", "Abrir e recolher o menu do painel", "", "Botão só com ícone leva aria-label"),
        ("chevron-down", "Expandir e recolher grupo, menu da conta", "", "Gira com a seção"),
        ("chevron-left", "Anterior (galeria, ingresso anterior)", "", "Próximo: chevron-right"),
        ("chevron-right", "Próximo (galeria, próximo ingresso)", "", ""),
        ("eye", "Ver (imagem ampliada, mostrar senha)", "", "Ocultar: eye-off"),
        ("eye-off", "Ocultar senha", "", ""),
        ("trash-2", "Excluir ou remover um item", "", "Sempre com confirmação"),
        ("rotate-cw", "Salvando ou atualizando", "", "Gira só enquanto salva"),
    ]),
    ("Áreas e entidades", [
        ("layout-dashboard", "Início do painel", "", "Sem uso hoje; reservado"),
        ("calendar", "Eventos e data da sessão", "", "Meus eventos no painel"),
        ("map-pin", "Local e endereço", "", ""),
        ("ticket", "Ingresso: Meus ingressos e o selo da Inteira", "Bilheteria", "Tipo de entrada sem desconto"),
        ("gift", "Kits", "Cortesia", ""),
        ("shopping-cart", "Carrinho", "", ""),
        ("tag", "Cupons", "Preço, tipo de entrada", ""),
        ("scan-line", "Portaria (leitura do QR Code)", "", ""),
        ("store", "Bilheteria (venda no local)", "", "Novo (30/12/2026)"),
        ("banknote", "Recebimentos", "", ""),
        ("receipt", "Reembolsos", "", ""),
        ("scale", "Conciliação", "circle-check", "Novo (30/12/2026)"),
        ("shield-alert", "Chargebacks (contestação no cartão)", "circle-alert", "Novo (30/12/2026)"),
        ("user-search", "Clientes e pedidos", "", ""),
        ("school", "Entidades (escolas e instituições)", "Meia estudante", ""),
        ("mail", "E-mail e modelos de e-mail", "", ""),
        ("users", "Usuários", "", ""),
        ("building", "Produtora", "", ""),
        ("file-text", "Políticas e textos", "", ""),
        ("wallet", "Conta de recebimento", "", ""),
        ("sliders", "Regras de venda", "", ""),
        ("award", "Regras de incentivo", "", ""),
        ("smartphone", "Carteira digital", "", ""),
    ]),
    ("Tipos de entrada (selo na compra)", [
        ("graduation-cap", "Meia-entrada estudante", "school", "Nome com \"estudante\""),
        ("id-card", "ID Jovem", "", "Nome com \"ID Jovem\" ou \"jovem\""),
        ("hand-heart", "Idoso (60+)", "", "Nome com \"idoso\" ou \"60\""),
        ("accessibility", "Pessoa com deficiência e acompanhante", "", "Nome com \"PCD\", \"deficiência\" ou \"acompanhante\""),
        ("book-open", "Professor", "school", "Nome com \"professor\""),
        ("baby", "Criança", "", "Nome com \"criança\""),
        ("ticket-percent", "Outras meias e descontos", "ticket", "Quando nenhum nome acima casa"),
    ]),
    ("Situação (sempre com texto ao lado)", [
        ("circle-check", "Sucesso: confirmado, disponível", "Conciliação", ""),
        ("circle-alert", "Atenção: documento da meia, falta algo", "Chargebacks", ""),
    ]),
]

# Tipo de entrada → ícone, pela ordem: o primeiro termo que aparece no nome (sem acento) decide.
TIPOS_DE_ENTRADA = [
    (("estudant",), "graduation-cap"),
    (("id jovem", "idjovem", "jovem"), "id-card"),
    (("idoso", "60"), "hand-heart"),
    (("pcd", "deficien", "acompanhante"), "accessibility"),
    (("professor",), "book-open"),
    (("crianc",), "baby"),
]


def nomes():
    return [nome for _, itens in CATALOGO for nome, *_ in itens]
