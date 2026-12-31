"""Catálogo de ícones do sistema: um ícone, um significado (padrão de interface M&S, como no Gestão de Contratos).

Fonte única para a tag {% icone %} (comum/templatetags/icones.py), a página de componentes, o documento
docs/aplicacao/padrao-de-icones.md e o teste tests/test_icones.py. Ícones da Lucide (ISC), copiados para
templates/icones/<nome>.html; age-60-plus é o único desenhado aqui. Revisado pelo usuário em 30/12/2026.
Cada linha: (nome do arquivo, uso, não usar para, observação).
"""

CATALOGO = [
    ("Ações", [
        ("plus", "Novo cadastro; mais um (quantidade)", "", "Sempre com texto: \"Novo evento\"; na quantidade, só o ícone com aria-label"),
        ("minus", "Menos um (quantidade)", "", "Só o ícone, com aria-label"),
        ("pencil", "Editar", "", ""),
        ("copy", "Duplicar ou copiar", "", ""),
        ("save", "Salvar", "", ""),
        ("trash-2", "Excluir ou remover um item", "", "Sempre com confirmação"),
        ("search", "Pesquisar", "", ""),
        ("list-filter", "Filtrar", "", ""),
        ("ellipsis-vertical", "Mais ações (menu ⋮)", "", "Botão só com ícone: aria-label e title"),
        ("download", "Baixar (PDF, CSV)", "", ""),
        ("upload", "Importar", "", ""),
        ("printer", "Imprimir", "", ""),
        ("qr-code", "Apresentar ingresso; Pix (forma de pagamento)", "scan-line", ""),
        ("refresh-cw", "Atualizar a situação (Pix)", "rotate-cw", "Botão só com ícone, com title"),
        ("external-link", "Ir para o site do banco (cartão)", "arrow-right", "Link que sai do Gestão de Shows"),
        ("receipt", "Comprovante do pagamento", "file-text", ""),
        ("credit-card", "Cartão de crédito", "wallet", ""),
        ("calendar-sync", "Pix Automático (parcelas mensais)", "repeat", ""),
        ("calendar-plus", "Adicionar à agenda", "calendar", ""),
        ("send", "Enviar ou reenviar", "mail", ""),
        ("menu", "Abrir e recolher o menu do painel", "", ""),
        ("chevron-down", "Expandir e recolher", "", "Gira com a seção"),
        ("chevron-left", "Anterior (galeria); Voltar (link e botão)", "", "Nunca a seta de texto ←"),
        ("arrow-up", "Subir na ordem (imagens, ingressos)", "", "Só o ícone, com aria-label e title"),
        ("arrow-down", "Descer na ordem (imagens, ingressos)", "", "Só o ícone, com aria-label e title"),
        ("chevron-right", "Próximo (galeria, ingresso)", "", ""),
        ("eye", "Ver, mostrar senha", "", ""),
        ("eye-off", "Ocultar senha", "", ""),
        ("loader-circle", "Salvando ou processando", "", "Gira só enquanto processa"),
        ("circle-help", "Ajuda contextual", "", "16 px, abre o tooltip"),
        ("settings", "Configurações", "", ""),
        ("log-out", "Sair", "", ""),
        ("history", "Histórico", "", ""),
        ("key-round", "Redefinir senha", "lock-keyhole", ""),
        ("user-check", "Reativar usuário", "", ""),
        ("user-x", "Desativar usuário", "trash-2", "Ação destrutiva: #B91C1C"),
    ]),
    ("Áreas e entidades", [
        ("layout-dashboard", "Início do painel", "", "Sem uso hoje; reservado"),
        ("calendar", "Eventos e data da sessão", "", ""),
        ("map-pin", "Local e endereço", "", ""),
        ("ticket", "Ingresso: Meus ingressos", "Bilheteria, Inteira", ""),
        ("package", "Kits", "gift", "Presente sugere gratuidade"),
        ("shopping-cart", "Carrinho", "", ""),
        ("tag", "Cupons", "Preço, tipo de entrada", ""),
        ("layers", "Lotes", "", ""),
        ("scan-line", "Portaria (leitura do QR Code)", "", ""),
        ("ticket-plus", "Bilheteria (venda de ingressos no local)", "ticket", ""),
        ("clipboard-list", "Clientes e pedidos; Ver pedido", "", ""),
        ("school", "Entidades (escolas e instituições)", "Estudante", ""),
        ("mail", "E-mail e modelos de e-mail", "", ""),
        ("users", "Usuários", "", ""),
        ("shield-check", "Permissões", "", ""),
        ("lock-keyhole", "Restrições de acesso", "", ""),
        ("building", "Produtora", "", ""),
        ("file-text", "Políticas e textos", "", ""),
        ("sliders", "Regras de venda", "", ""),
        ("badge-percent", "Regras de incentivo", "", "Benefício"),
        ("wallet", "Carteira digital (Google, Apple)", "Conta de recebimento", ""),
    ]),
    ("Financeiro", [
        ("banknote", "Recebimentos", "", ""),
        ("undo-2", "Reembolsos (devolução)", "", ""),
        ("arrow-left-right", "Conciliação", "", ""),
        ("shield-alert", "Chargebacks (contestação no cartão)", "", ""),
        ("landmark", "Conta de recebimento (banco)", "wallet", ""),
    ]),
    ("Tipos de entrada (selo na compra, na carteira e na portaria)", [
        ("graduation-cap", "Estudante", "school", "Categoria Estudante"),
        ("id-card", "ID Jovem", "", "Categoria ID Jovem"),
        ("age-60-plus", "60+ (desenhado no projeto)", "", "No selo pequeno, só o texto 60+; o ícone a partir de 20 px"),
        ("accessibility", "PCD", "", "Categoria PCD"),
        ("users-round", "Acompanhante", "accessibility", "Categoria Acompanhante"),
        ("book-open", "Professor", "school", "Categoria Professor"),
        ("baby", "Criança", "", "Categoria Criança"),
        ("ticket-percent", "Outras meias (selo Meia)", "ticket", "Categoria Meia"),
        ("gift", "Cortesia", "Kits", "Categoria Cortesia"),
    ]),
    ("Situação (sempre com texto ao lado)", [
        ("circle-check", "Confirmado, disponível", "", "#047857"),
        ("check", "Aplicar (cupom)", "circle-check", "No botão, com o texto Aplicar"),
        ("x", "Fechar janela", "circle-x", "Só no canto da janela; circle-x é remover"),
        ("clock", "Pendente", "", "#B45309"),
        ("circle-alert", "Atenção (documento da meia, falta algo)", "", "#B45309"),
        ("triangle-alert", "Alerta importante", "", "#B91C1C ou #B45309"),
        ("circle-x", "Cancelado; na portaria, recusado; Cancelar ingresso", "", "#64748B; #B91C1C na portaria e na ação"),
        ("calendar-x", "Portaria: ingresso de outra sessão", "arrow-left-right", "#B91C1C"),
        ("wifi-off", "Sem conexão (portaria)", "", "#B91C1C"),
    ]),
]

# Tamanhos (px) por aplicação, aplicados pelo CSS (.icone e as classes icone-NN).
TAMANHOS = [("Menu lateral do painel", 20), ("Menu superior", 18), ("Botões com texto", 16), ("Ações em tabelas", 16),
            ("Selos de ingresso", 14), ("Ajuda contextual", 16), ("Estados vazios", 40)]

CORES = [("Navegação padrão", "#475569"), ("Identidade institucional", "#142B55"), ("Selecionado e ação principal", "#1D4ED8"),
         ("Confirmado", "#047857"), ("Pendente", "#B45309"), ("Erro ou ação destrutiva", "#B91C1C"), ("Inativo", "#64748B")]


def nomes():
    return [nome for _, itens in CATALOGO for nome, *_ in itens]
