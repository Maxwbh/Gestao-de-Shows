# Padrão de interface M&S

Regras comuns às telas do Gestão de Shows, a partir da [revisão MS-UX](../planejamento/revisao-ux.md#padrão-de-interface-ms-ms-ux--28122026). A referência visual fica no **catálogo de componentes** da aplicação (`/painel/configuracoes/componentes/`, só para o Administrador), feito com as mesmas classes das telas.

## Ícones

Um ícone, um significado. Tabelas, regras e a escolha do ícone do tipo de entrada em [padrão de ícones](padrao-de-icones.md).

## Ajuda

- Nenhum comentário permanente por padrão. A explicação fica no **ⓘ** ao lado do rótulo: `{% load ajuda %}` e `{% ajuda "id" "Rótulo" %}texto{% endajuda %}`, dentro de `<div class="rotulo-campo">` ou no título (`<h2 class="rotulo-campo">`).
- O campo aponta para o texto com `aria-describedby="id"`. O ⓘ abre por clique, toque ou Enter e fecha com Esc, com outro toque ou outro ⓘ; o preenchimento não se perde.
- Ficam visíveis: erros (junto ao campo, `.erro`), consequências financeiras ou operacionais (`.aviso`) e, quando indispensável, uma frase curta (`.dica`).
- Sem termos internos (nomes de serviços, versões, código) nas telas do operador.

## Campos

| Informação | Classe dentro de `linha-campos` | Largura |
|---|---|---|
| CEP | `campo-cep` | 150 px |
| UF | `campo-uf` | 104 px |
| Quantidade | `campo-qtd` | 140 px |
| Quantidade com rótulo longo | `campo-qtd-largo` | rótulo até 250 px, campo 140 px |
| Percentual | `campo-pct` | 140 px |
| Valor em R$ | `campo-dinheiro` | 180 px |
| Data e hora | `campo-datahora` | 240 px |
| Nome, e-mail, descrição | `campo` | linha toda |

A unidade vai no rótulo: "Prazo de pagamento (min)", "Desconto (%)". Campos e botões têm 44 px de altura, a área de toque mínima.

## Escolhas e seções

| Situação | Componente |
|---|---|
| Duas a quatro opções | Pílulas (`label.pilula` com radio) |
| Permissões independentes | Caixas de marcar (`label.opcao`) |
| Lista longa (cinco opções ou mais, como as parcelas) | `select` ou combobox com pesquisa; opção curta e o texto completo da escolhida logo abaixo |
| Poucas opções numa linha de campos que precisa caber inteira (como o tipo de desconto de cada cupom do kit) | `select` com o nome completo de cada opção ("Percentual (%)", "Valor (R$)"), da largura dos campos vizinhos |
| Campo que só vale numa escolha | `data-mostrar-se="campo=valor"` (`condicional.js`); `data-rotulo-por` troca o rótulo |
| Configurações avançadas | `details.mais-opcoes` ou `details.secao-recolhivel`, começam recolhidas |
| Dados que não mudam mais | Resumo de consulta (`dl.leitura-linhas`), não campos desabilitados |

Sem JavaScript, os blocos condicionais aparecem. Um bloco com erro (`aria-invalid`) nunca é escondido. Quando um campo escondido não deve valer, o servidor também o descarta.

## Ações

- Barra de ações (`.acoes`): voltar ou cancelar à esquerda, ação principal à direita.
- Um só botão principal (`.botao`) por tela; o resto em `.botao-secundario` ou `.link`.
- Ação que apaga, cancela ou reembolsa: `.botao.botao-perigo`, com confirmação.

## Navegação

- Menu lateral em grupos recolhíveis; o grupo da tela atual abre sozinho.
- Nas telas de um evento, o **Evento atual** fica no alto do menu. O que vale para todos os eventos fica em **Produtora e equipe** e **Vendas e recebimento**; o que vale só para um evento, no botão **Configurar evento** do topo do evento.
- No máximo dois níveis: grupo e item. Grupo com um item só vira acesso direto (Clientes e pedidos).
- Menus suspensos (`details data-menu`, em `menus.js`): Escape fecha e devolve o foco ao botão; clicar fora ou sair com Tab também fecha.
- Janelas (`.janela`) rolam por dentro, com os botões presos embaixo, para caber no celular deitado.
- Lista de um campo com pesquisa (combobox): a altura cabe no espaço visível, abre para cima quando há mais espaço acima, e só ela rola. Escape fecha primeiro a lista, depois a janela.
- Ajuda ⓘ: uma orientação curta, sem links; links vão para "Configurações relacionadas" abaixo do título. O ⓘ fica a pelo menos 10 px do campo, para o toque na borda do campo não abrir a ajuda.
- Botão que age sobre itens marcados diz quantos: "Aplicar a 2 ingressos"; sem nenhum, "Selecione um ingresso", desativado. Depois de um erro, a marcação volta como estava.
- Prévia calculada no servidor ao digitar: "Atualizando…" já na edição, só a resposta dos dados atuais vale, e a falha mostra "Prévia indisponível" com "Tentar novamente".
- Formulário longo em seções: com erro, abrem só as seções com erro; uma seção que não se aplica (cartão desligado) não aparece.
- O menu da conta (o nome no topo) é igual em todas as áreas: Minhas funções, Trocar área, Perfil e segurança e Sair.

## Confirmação e avisos

Mesmo modelo do gestao-contrato (janela de confirmação e `showToast`).

- **Confirmação** de ação que muda dados ou avisa alguém: sempre `{% load confirmar %}{% confirmar_acao "Título?" acao="..." texto="..." cancelar=url %}corpo e campos{% endconfirmar_acao %}` (`comum/templatetags/confirmar.py`). A janela tem título, × no canto, a mensagem, **Cancelar** (×) e o botão da ação (✓). `variante="perigo"` deixa o botão vermelho e põe o foco em Cancelar: use em excluir, cancelar, fechar venda, liberar e regerar. Esc e o × fazem o mesmo que Cancelar. Um `cancelar="#ancora"` só fecha a janela e mantém o que foi digitado. Sem JavaScript, a janela aparece no alto da página. Nenhuma tela monta caixa própria de confirmação, e `confirm()` e `alert()` do navegador não são usados.
- **Avisos** (`messages` do Django): `{% include "_avisos.html" %}` mostra avisos flutuantes no canto superior direito, logo abaixo do cabeçalho, cada um com × para fechar. Sucesso e informação somem em 6 s, com pausa enquanto o mouse está em cima ou o foco está dentro; erro e atenção (`role="alert"`) ficam até a pessoa fechar. Pelo JavaScript, use `window.avisar("Texto", "success" | "info" | "warning" | "error")`.
- O aviso "sem lugar" do pedido (`pedidos/_sem_lugar.html`) é um alerta com OK, não uma confirmação.

## Verificação

Toda tela nova ou revista passa no axe (WCAG 2.1 AA) a 360 e 1.280 px, sem rolagem lateral, e é usada pelo teclado. Uma área que rola tem `role="region"`, nome e `tabindex="0"`.
