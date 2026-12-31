# Padrão de ícones

Mesmo padrão do Gestão de Contratos (`docs/development/PADRAO_INTERFACE.md`, §5): um ícone, um
significado, tabelas por grupo e a coluna "Não usar para". Biblioteca única: [Lucide](https://lucide.dev)
(licença ISC, em `app/templates/icones/LICENSE-lucide.txt`), copiada ícone a ícone para
`app/templates/icones/<nome>.html`, sem dependência externa. O único desenhado no projeto é o `age-60-plus`.
Revisado e aprovado pelo usuário com ajustes em 30/12/2026.

## Como usar no Django

```django
{% load icones %}
<a href="…">{% icone "ticket-plus" %}Bilheteria</a>
<button type="button" aria-label="Mais ações" title="Mais ações">{% icone "ellipsis-vertical" %}</button>
{% icone tipo_entrada.icone "icone-14" %}
```

- A fonte única é `app/configuracoes/icones.py`. A tag `{% icone %}` (`comum/templatetags/icones.py`) só aceita
  nomes do catálogo: um nome fora dele é erro na página, e `tests/test_icones.py` falha.
- A página **Configurações › Catálogo de componentes** (seção Ícones) mostra cada ícone, os tamanhos e as cores.
- Ícone novo: copiar o SVG da Lucide para `templates/icones/` com o mesmo cabeçalho dos demais e
  acrescentar a linha no catálogo.

## Regras

- Uma biblioteca só (Lucide) e nenhum emoji na interface.
- Um ícone, um significado; nunca o mesmo ícone, nem a mesma situação, repetido na mesma linha.
- Ícone ao lado de texto é decorativo (`aria-hidden="true"`, já no arquivo). Ação só com ícone leva
  `aria-label` e `title` (tooltip), com foco visível; no celular, área de toque de 44 × 44 px.
- Sem ícone decorativo em todo campo de formulário.
- O nome ao lado de um selo não repete o selo: "Meia-entrada idoso (60+)" com o selo 60+ aparece como "Meia-entrada idoso" (`TipoEntrada.nome_complemento`).
- Ações secundárias ficam no menu ⋮ (`ellipsis-vertical`); a principal fica visível. Cada item do menu leva o ícone da ação, a 16 px, na cor de navegação; o item destrutivo, separado, em vermelho; "Fechar" (celular) fica só com texto (aprovado pelo usuário, 30/12/2026).
- Cores fortes só para ação relevante e situação; o resto usa a cor de navegação.
- Situação sempre com texto ao lado (o ícone não é a única pista).
- Traço de 1,75 a 2 px (padrão 1,85; o 60+ usa 1,5 por causa do texto).

## Tamanhos

| Aplicação | Tamanho |
|---|---|
| Menu lateral do painel | 20 px |
| Menu superior | 18 px |
| Botões com texto | 16 px |
| Ações em tabelas | 16 px |
| Selos de ingresso | 14 px |
| Ajuda contextual | 16 px |
| Estados vazios | 40 px |

As classes `icone-14`, `icone-16`, `icone-18` e `icone-40` ajustam o tamanho quando o contexto não basta.

## Cores

| Uso | Cor | Variável |
|---|---|---|
| Navegação padrão | `#475569` | `--icone-navegacao` |
| Identidade institucional | `#142B55` | `--icone-institucional` |
| Selecionado e ação principal | `#1D4ED8` | `--icone-selecionado` |
| Confirmado | `#047857` | `--icone-confirmado` |
| Pendente | `#B45309` | `--icone-pendente` |
| Erro ou ação destrutiva | `#B91C1C` | `--icone-erro` |
| Inativo | `#64748B` | `--icone-inativo` |

## 1. Ações

| Ícone | Uso | Não usar para | Observação |
|---|---|---|---|
| `plus` | Novo cadastro | — | Sempre com texto: "Novo evento" |
| `pencil` | Editar | — |  |
| `copy` | Duplicar ou copiar | — |  |
| `save` | Salvar | — |  |
| `trash-2` | Excluir ou remover um item | — | Sempre com confirmação |
| `search` | Pesquisar | — |  |
| `list-filter` | Filtrar | — |  |
| `ellipsis-vertical` | Mais ações (menu ⋮) | — | Botão só com ícone: aria-label e title |
| `download` | Baixar (PDF, CSV) | — |  |
| `upload` | Importar | — |  |
| `printer` | Imprimir | — |  |
| `qr-code` | Apresentar ingresso | scan-line |  |
| `calendar-plus` | Adicionar à agenda | calendar |  |
| `send` | Enviar ou reenviar | mail |  |
| `menu` | Abrir e recolher o menu do painel | — |  |
| `chevron-down` | Expandir e recolher | — | Gira com a seção |
| `chevron-left` | Anterior (galeria, ingresso) | — |  |
| `chevron-right` | Próximo (galeria, ingresso) | — |  |
| `eye` | Ver, mostrar senha | — |  |
| `eye-off` | Ocultar senha | — |  |
| `loader-circle` | Salvando ou processando | — | Gira só enquanto processa |
| `circle-help` | Ajuda contextual | — | 16 px, abre o tooltip |
| `settings` | Configurações | — |  |
| `log-out` | Sair | — |  |
| `history` | Histórico | — |  |
| `key-round` | Redefinir senha | lock-keyhole |  |
| `user-check` | Reativar usuário | — |  |
| `user-x` | Desativar usuário | trash-2 | Ação destrutiva: #B91C1C |

## 2. Áreas e entidades

| Ícone | Uso | Não usar para | Observação |
|---|---|---|---|
| `layout-dashboard` | Início do painel | — | Sem uso hoje; reservado |
| `calendar` | Eventos e data da sessão | — |  |
| `map-pin` | Local e endereço | — |  |
| `ticket` | Ingresso: Meus ingressos | Bilheteria, Inteira |  |
| `package` | Kits | gift | Presente sugere gratuidade |
| `shopping-cart` | Carrinho | — |  |
| `tag` | Cupons | Preço, tipo de entrada |  |
| `layers` | Lotes | — |  |
| `scan-line` | Portaria (leitura do QR Code) | — |  |
| `ticket-plus` | Bilheteria (venda de ingressos no local) | ticket |  |
| `clipboard-list` | Clientes e pedidos; Ver pedido | — |  |
| `school` | Entidades (escolas e instituições) | Estudante |  |
| `mail` | E-mail e modelos de e-mail | — |  |
| `users` | Usuários | — |  |
| `shield-check` | Permissões | — |  |
| `lock-keyhole` | Restrições de acesso | — |  |
| `building` | Produtora | — |  |
| `file-text` | Políticas e textos | — |  |
| `sliders` | Regras de venda | — |  |
| `badge-percent` | Regras de incentivo | — | Benefício |
| `wallet` | Carteira digital (Google, Apple) | Conta de recebimento |  |

## 3. Financeiro

| Ícone | Uso | Não usar para | Observação |
|---|---|---|---|
| `banknote` | Recebimentos | — |  |
| `undo-2` | Reembolsos (devolução) | — |  |
| `arrow-left-right` | Conciliação | — |  |
| `shield-alert` | Chargebacks (contestação no cartão) | — |  |
| `landmark` | Conta de recebimento (banco) | wallet |  |

## 4. Tipos de entrada (selo na compra, na carteira e na portaria)

| Ícone | Uso | Não usar para | Observação |
|---|---|---|---|
| `graduation-cap` | Estudante | school | Categoria Estudante |
| `id-card` | ID Jovem | — | Categoria ID Jovem |
| `age-60-plus` | 60+ (desenhado no projeto) | — | No selo pequeno, só o texto 60+; o ícone a partir de 20 px |
| `accessibility` | PCD | — | Categoria PCD |
| `users-round` | Acompanhante | accessibility | Categoria Acompanhante |
| `book-open` | Professor | school | Categoria Professor |
| `baby` | Criança | — | Categoria Criança |
| `ticket-percent` | Outras meias (selo Meia) | ticket | Categoria Meia |
| `gift` | Cortesia | Kits | Categoria Cortesia |

## 5. Situação (sempre com texto ao lado)

| Ícone | Uso | Não usar para | Observação |
|---|---|---|---|
| `circle-check` | Confirmado, disponível | — | #047857 |
| `clock` | Pendente | — | #B45309 |
| `circle-alert` | Atenção (documento da meia, falta algo) | — | #B45309 |
| `triangle-alert` | Alerta importante | — | #B91C1C ou #B45309 |
| `circle-x` | Cancelado; na portaria, recusado | — | #64748B; #B91C1C na portaria |
| `calendar-x` | Portaria: ingresso de outra sessão | arrow-left-right | #B91C1C |
| `wifi-off` | Sem conexão (portaria) | — | #B91C1C |

## Tipo de entrada: a categoria decide

O ícone e o texto do selo vêm do campo **categoria** do tipo de entrada (`TipoEntrada.categoria`), não de
palavras no nome. A categoria não muda preço, direito nem documento. Ela fica no suporte
(`/suporte/` › Tipos de entrada); a migração `cadastros 0006` classificou uma vez os tipos que já existiam.

| Categoria | Selo | Ícone |
|---|---|---|
| Inteira | Inteira | sem ícone |
| Estudante | Estudante | `graduation-cap` |
| ID Jovem | ID Jovem | `id-card` |
| Idoso | 60+ | sem ícone no selo: o texto 60+ é o selo; `age-60-plus` a partir de 20 px |
| PCD | PCD | `accessibility` |
| Acompanhante | Acompanhante | `users-round` |
| Professor | Professor | `book-open` |
| Criança | Criança | `baby` |
| Meia (outras) | o rótulo curto, ou Meia | `ticket-percent` |
| Cortesia | Cortesia | `gift` |

A lista mostra só o selo curto ("60+", e não "Meia-entrada idoso (60+)"); o nome completo fica no `title` e
para o leitor de tela.

### O 60+ (`age-60-plus`)

Desenhado no projeto: "60+" dentro de um círculo, traço fino, monocromático, `currentColor`, fundo
transparente, sem referência a limitação física. Legível de 20 a 24 px.

## Trocas aprovadas (30/12/2026)

| Onde | Antes | Agora |
|---|---|---|
| Kits | `gift` | `package` |
| Bilheteria | `store` | `ticket-plus` |
| Reembolsos | `receipt` | `undo-2` |
| Conciliação | `scale` | `arrow-left-right` |
| Clientes e pedidos | `user-search` | `clipboard-list` |
| Conta de recebimento | `wallet` | `landmark` |
| Carteira digital | `smartphone` | `wallet` |
| Regras de incentivo | `award` | `badge-percent` |
| Salvando | `rotate-cw` | `loader-circle` |
| Idoso | `hand-heart` | selo 60+ (`age-60-plus`) |
| Inteira | `ticket` | sem ícone |
| Menu ⋮ e ajuda ⓘ | desenho próprio | `ellipsis-vertical` e `circle-help` |
| Adicionar à agenda | `calendar` | `calendar-plus` |
| Reserva no checkout | caractere ⏱ | `clock` |
| Portaria sem conexão | caractere ⌁ | `wifi-off` |
| Portaria: liberado, meia, recusado | caracteres ✓ ! ✕ | `circle-check`, `circle-alert`, `circle-x` |
| Portaria: outra sessão | caractere ⇄ | `calendar-x` |
| Portaria: linha Tipo e busca | só o nome | selo da categoria e o nome, se diferente |
| Ingresso e galeria: anterior e próximo | caracteres ‹ › | `chevron-left`, `chevron-right` (com tooltip) |
| Ingresso: Baixar PDF e aviso da meia | sem ícone | `download` e `circle-alert` |
| Meus ingressos › Cancelados | "Cancelado · reembolsado" em vermelho | `circle-x` e "Reembolsado" ou "Cancelado" na cor de inativo |
| Menu ⋮ do ingresso | só texto | `download`, `clipboard-list`, `send`, `wallet` e `circle-x` (Cancelar) |
| Menu ⋮ dos usuários | só texto | `pencil`, `shield-check`, `calendar`, `key-round`, `user-check`, `history` e `user-x` (Desativar) |
| Carrinho › linha do ingresso | só o nome; "Remover" em texto | só o selo da categoria (o nome completo no title e para leitor de tela); valor alinhado à direita (o preço cheio riscado embaixo); `trash-2` só com ícone no canto superior direito |
| Carrinho › cupom do ingresso | "Remover desconto deste ingresso" em texto | uma linha: `tag`, código, desconto alinhado ao valor e `circle-x` na coluna da lixeira |
| Carrinho e Pagamento › cupom em um ingresso | "Cupom neste ingresso" | discreto `plus` + "Cupom" em todo ingresso pago (o de R$ 0,00 não recebe cupom); abre uma janela com `tag`, o campo, `check` + "Aplicar" e `x` para fechar |
| Carrinho e Pagamento › Aplicar cupom | "Aplicar a todos os ingressos elegíveis" | `check` + "Aplicar"; o alcance ("Vale em 4 de 4 · Escolher os ingressos") embaixo; cupom aplicado em linha com `tag` e `circle-x` |
| Pagamento › resumo | nome completo, evento repetido em cada linha, "Remover desconto deste ingresso" em texto | evento e data uma vez; selo + participante; valores alinhados à direita; mesmo desenho do carrinho (`_janela_cupom.html` compartilhado) |
| Pagamento › forma de pagamento | só texto | `qr-code` Pix, `calendar-sync` Pix Automático, `credit-card` Cartão de crédito |
| Pix › tela do QR Code | sem ícones; "✓" de texto ao copiar; Atualizar com texto quebrando a linha | título com `qr-code` (Cartão: `credit-card`; Pix Automático do kit: `calendar-sync`); `copy` + "Copiar código Pix" vira `check` + "Código copiado"; Atualizar só com `refresh-cw` (title); QR Code centralizado |
| Cartão › link do banco | "Ir para o pagamento no C6" e Atualizar quebrando linha; selo sem o ponto; parcela sem juros repetida embaixo da lista | `external-link` + "Pagar no C6" (na volta: "Abrir o C6 de novo"); Atualizar só com `refresh-cw`; selo "Aguardando pagamento" com o ponto, como no Pix; o detalhe da parcela só aparece com acréscimo |
| Pedido confirmado | ✓ do título desenhado à mão (aparecia como círculo cheio); botões só com texto; tipo com o nome completo; Corrigir sublinhado e Reenviar sem | título com `circle-check` verde (também no kit pago); `ticket` Ver meus ingressos, `receipt` Comprovante, `qr-code` Abrir ingresso, `download` Baixar PDF, `send` Reenviar e `pencil` Corrigir no mesmo estilo; selo do tipo ao lado do nome |
| Ingresso aberto | selo "Válido para a entrada" sem ícone; "Local, horário e pedido" e Voltar só com texto; itens do menu da agenda sem ícone | `circle-check` no selo (cancelado: `circle-x`); `map-pin` em Local, horário e pedido; `chevron-left` em Voltar; `external-link` em Google Agenda e Outlook, `download` no .ics |
| Meus ingressos | "Abrir ingresso" só com texto; abas vazias com uma frase solta | `qr-code` em Abrir ingresso (igual ao pedido confirmado); aba vazia num quadro com ícone grande: `ticket` (Próximos), `history` (Histórico), `circle-x` (Cancelados) |
| Kits (venda, compra e Meus kits) | "← Venda de kits" com seta de texto; − e + de texto na quantidade; botões só com texto; situação do cupom sem ícone | `chevron-left` em Venda de kits; `minus`/`plus` na quantidade (só o ícone, com aria-label); `package` em Comprar kit; `tag` em Usar cupom; `circle-check` verde na situação Disponível |
| Meus kits | selo Pago sem ícone; só "Disponível" com ícone; Cancelar o kit e links de pagamento só com texto; estado vazio mandava para "Kits e pacotes" do evento (não existe mais) | selo Pago verde com `circle-check`; situação `circle-check` (Disponível), `circle-x` (Esgotado, Cancelado, Expirado), `circle-alert` (Suspenso, Pausado); `circle-x` em Cancelar o kit; `qr-code`/`credit-card` nos links de pagamento e em Pagar parcela; vazio com `package` e botão Ver kits à venda (/VendaKit) |
| Pedido de kit | cupons do kit pago com a situação só em texto; Ver meus cupons, Comprar de novo, Ver kits à venda e Ver eventos só com texto; prazo terminado sem sinal visual | `package` no nome de cada kit; situação do cupom igual a Meus kits (parcial `kits/_situacao_cupom.html`); `tag` em Ver meus cupons; `clock` no título de prazo terminado e de pagamento após o prazo; `package` em Comprar de novo e Ver kits à venda; `calendar` em Ver eventos |
| Parcela do kit (Pix Automático em atraso) | Copiar e Atualizar só com texto; Gerar Pix sem ícone; parcela paga sem sinal; Voltar sem seta | `circle-alert` laranja no título da parcela em atraso; Copiar com `copy`/`check` e Atualizar só com `refresh-cw` (igual ao Pix da compra); `qr-code` em Gerar Pix; `circle-check` em Parcela paga; `chevron-left` em Voltar para Meus kits |
| Revisão geral (todas as telas) | ← ‹ de texto em Voltar (cerca de 25 telas); → em Salvar e continuar; ↑ ↓ para ordenar; ✓ nas etapas, no Salvo às e no checklist; ✓ Seu evento está no ar; × e ‹ › no carrossel em tela cheia, no alerta e nas etiquetas do combobox; ▾ nos menus; Baixar e Filtrar só com texto | `chevron-left` em todo Voltar; `chevron-right` depois de Salvar e continuar; `arrow-up`/`arrow-down` só com o ícone; `check` nas etapas, no Salvo às e nas abas de participantes; `circle-check`/`circle-alert` no checklist; `circle-check` no título de evento publicado; `x` para fechar janela; `circle-x` para tirar etiqueta; `chevron-down` (máscara CSS) nos menus; `download` em Baixar; `list-filter` em Filtrar. Ficam › nas trilhas e em caminhos de menu, → entre preço antigo e novo e × de multiplicação (tipografia) |
| Carrinho › meia-entrada | ⓘ em cada linha e "Cupom neste ingresso" | um só ⓘ no Resumo, com o documento de cada tipo |
| Carrinho › Tenho um cupom | só texto | `tag` |
| Carrinho vazio | só texto | `shopping-cart` a 40 px, na cor de inativo |
