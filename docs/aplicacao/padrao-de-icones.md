# Padrão de ícones

Mesmo padrão do Gestão de Contratos (`docs/development/PADRAO_INTERFACE.md`, §5): um ícone, um
significado, tabelas por grupo e a coluna "Não usar para". O Gestão de Contratos usa Font Awesome; aqui os
ícones são SVG da [Lucide](https://lucide.dev) (licença ISC), copiados um a um para
`app/templates/icones/<nome>.html`, sem dependência externa.

A fonte única é `app/configuracoes/icones.py`. A página **Configurações › Catálogo de componentes**
(seção Ícones) mostra cada ícone desenhado, e `app/tests/test_icones.py` impede ícone sem catálogo,
ícone repetido no catálogo e ícone repetido em duas áreas do menu do painel.

Regras gerais:

- Um ícone, um significado: a mesma ação ou área usa o mesmo ícone em todas as telas, e um ícone não
  representa duas coisas diferentes.
- Ícone ao lado de texto é decorativo (`aria-hidden="true"`, já no arquivo). Botão só com ícone leva
  `aria-label` com a ação.
- Situação sempre com texto ao lado (o ícone não é a única pista).
- Ícone novo: copiar o SVG da Lucide para `templates/icones/`, com o mesmo cabeçalho dos demais, e
  acrescentar a linha em `configuracoes/icones.py`. Ícone fora das tabelas pode ser usado numa tela;
  ao repetir em outra, entra aqui.
- Particular deste projeto: o selo do **tipo de entrada** na compra usa o ícone do tipo (tabela 3), para
  Inteira, Meia, 60+, PCD etc. não ficarem iguais (pedido do usuário, 30/12/2026).

## 1. Ações

| Ícone | Uso | Não usar para | Observação |
|---|---|---|---|
| `menu` | Abrir e recolher o menu do painel | — | Botão só com ícone leva aria-label |
| `chevron-down` | Expandir e recolher grupo, menu da conta | — | Gira com a seção |
| `chevron-left` | Anterior (galeria, ingresso anterior) | — | Próximo: chevron-right |
| `chevron-right` | Próximo (galeria, próximo ingresso) | — |  |
| `eye` | Ver (imagem ampliada, mostrar senha) | — | Ocultar: eye-off |
| `eye-off` | Ocultar senha | — |  |
| `trash-2` | Excluir ou remover um item | — | Sempre com confirmação |
| `rotate-cw` | Salvando ou atualizando | — | Gira só enquanto salva |

## 2. Áreas e entidades

| Ícone | Uso | Não usar para | Observação |
|---|---|---|---|
| `layout-dashboard` | Início do painel | — | Sem uso hoje; reservado |
| `calendar` | Eventos e data da sessão | — | Meus eventos no painel |
| `map-pin` | Local e endereço | — |  |
| `ticket` | Ingresso: Meus ingressos e o selo da Inteira | Bilheteria | Tipo de entrada sem desconto |
| `gift` | Kits | Cortesia |  |
| `shopping-cart` | Carrinho | — |  |
| `tag` | Cupons | Preço, tipo de entrada |  |
| `scan-line` | Portaria (leitura do QR Code) | — |  |
| `store` | Bilheteria (venda no local) | — | Novo (30/12/2026) |
| `banknote` | Recebimentos | — |  |
| `receipt` | Reembolsos | — |  |
| `scale` | Conciliação | circle-check | Novo (30/12/2026) |
| `shield-alert` | Chargebacks (contestação no cartão) | circle-alert | Novo (30/12/2026) |
| `user-search` | Clientes e pedidos | — |  |
| `school` | Entidades (escolas e instituições) | Meia estudante |  |
| `mail` | E-mail e modelos de e-mail | — |  |
| `users` | Usuários | — |  |
| `building` | Produtora | — |  |
| `file-text` | Políticas e textos | — |  |
| `wallet` | Conta de recebimento | — |  |
| `sliders` | Regras de venda | — |  |
| `award` | Regras de incentivo | — |  |
| `smartphone` | Carteira digital | — |  |

## 3. Tipos de entrada (selo na compra)

| Ícone | Uso | Não usar para | Observação |
|---|---|---|---|
| `graduation-cap` | Meia-entrada estudante | school | Nome com "estudante" |
| `id-card` | ID Jovem | — | Nome com "ID Jovem" ou "jovem" |
| `hand-heart` | Idoso (60+) | — | Nome com "idoso" ou "60" |
| `accessibility` | Pessoa com deficiência e acompanhante | — | Nome com "PCD", "deficiência" ou "acompanhante" |
| `book-open` | Professor | school | Nome com "professor" |
| `baby` | Criança | — | Nome com "criança" |
| `ticket-percent` | Outras meias e descontos | ticket | Quando nenhum nome acima casa |

## 4. Situação (sempre com texto ao lado)

| Ícone | Uso | Não usar para | Observação |
|---|---|---|---|
| `circle-check` | Sucesso: confirmado, disponível | Conciliação |  |
| `circle-alert` | Atenção: documento da meia, falta algo | Chargebacks |  |

## Como o tipo de entrada escolhe o ícone

O tipo de entrada não tem campo de ícone: ele sai do nome e do rótulo curto, sem acento e sem diferença
de maiúsculas, pelo primeiro termo que aparecer (`TipoEntrada.icone`):

- “estudant” → `graduation-cap`
- “id jovem”, “idjovem”, “jovem” → `id-card`
- “idoso”, “60” → `hand-heart`
- “pcd”, “deficien”, “acompanhante” → `accessibility`
- “professor” → `book-open`
- “crianc” → `baby`
- nenhum termo e preço cheio (100% da Inteira, sem meia) → `ticket`
- nenhum termo nos demais casos → `ticket-percent`

## Trocas feitas na criação do padrão (30/12/2026)

| Onde | Antes | Agora | Motivo |
|---|---|---|---|
| Menu › Bilheteria | `ticket` | `store` | `ticket` é o ingresso |
| Menu › Conciliação | `circle-check` | `scale` | `circle-check` é sucesso |
| Menu › Chargebacks | `circle-alert` | `shield-alert` | `circle-alert` é atenção |
| Selo do tipo de entrada | `ticket` em todos | ícone do tipo | Tipos diferentes com o mesmo ícone |
