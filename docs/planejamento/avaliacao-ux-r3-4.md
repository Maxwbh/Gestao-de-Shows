# 3.4ª revisão de UX — Financeiro

Parecer recebido: três problemas de alta prioridade antes de usar o CSV como base única do fechamento, quatro de média prioridade e uma sugestão de nível 5 (contestações). Esta é a triagem do que foi feito.

O pedido foi consultar outros assistentes nas dúvidas. Não houve esse acesso nesta rodada. As escolhas seguem os critérios de aceite do próprio relatório. Nenhuma regra de preço, prazo ou política foi criada.

## Alta prioridade

| Item | Situação | O que mudou |
|---|---|---|
| F01 · O CSV podia sair com o evento escolhido em outra aba | Corrigido | Todo link da tela (abas, paginação, filtros, os dois CSV) leva o número do evento mostrado, mesmo quando ele veio da última escolha guardada. Trocar de evento em outra aba não muda um link que já está na tela. Um número de evento inexistente ou sem acesso responde "não encontrado", na tela e no CSV. |
| F02 · Data inválida exportava todos os pedidos | Corrigido | As datas digitadas ficam no campo, o cursor vai para o campo com erro e a mensagem diz o que corrigir ("Data inválida. Use dd/mm/aaaa." ou "A data final deve ser igual ou posterior à inicial."). Com erro, a tela não mostra totais nem lista e esconde a exportação. O acesso direto ao CSV com data inválida responde com erro e sem anexo. Período válido sem vendas exporta só o cabeçalho. O nome do arquivo traz o evento e o período, por exemplo `recebimentos-festival-2026-12-01-a-2026-12-28.csv`. |
| F03 · Centavos do acréscimo do cartão se perdiam no rateio | Corrigido | O acréscimo é rateado por cobrança, entre todos os itens do pedido, antes de separar por evento. O método é o do maior resto, e o empate vai para o item mais antigo. Exemplo do relatório: 3 × R$ 64,00 com R$ 10,00 de acréscimo dá 3,34 + 3,33 + 3,33, total R$ 202,00. A soma das partes é sempre o acréscimo cobrado, também com preços diferentes e itens de dois eventos. Uma devolução parcial não muda a parte dos itens que ficam. O borderô usa o mesmo cálculo. |

## Média prioridade

| Item | Situação | O que mudou |
|---|---|---|
| Painel e CSV com valores diferentes sob o mesmo título depois de um reembolso | Corrigido | A lista e o CSV têm Recebido, Devolvido e Saldo por pedido, e a data do pagamento separada da data da devolução. O "Valor pago" do topo é a soma dos saldos. Com o filtro de situação, a lista diz "1 pedido filtrado (situação): recebido · devolvido · saldo" e avisa que os totais do topo são do período inteiro. Os cartões passaram a "Recebido" e "Devolvido". |
| Reembolso manual sem prévia do valor | Corrigido | Ao marcar os ingressos, a tela soma na hora: "2 ingressos · Devolver R$ 128,00 · Restam R$ 40,00". "Revisar reembolso" abre a revisão antes de gravar: participantes, sessão, valor de cada item, o que acontece ao confirmar e o motivo. "Confirmar reembolso de R$ X" fica desabilitado enquanto o registro é processado, e um segundo clique não envia de novo. "Voltar e alterar" mantém a escolha. O valor da revisão vem do servidor, com as mesmas regras do registro. |
| Total fora da primeira tela no celular | Corrigido | Evento, período e resultado (Recebido, Devolvido, Valor pago) vêm primeiro. Filtrar e Exportar CSV ficam juntos. A visão de todos os eventos foi para o fim da página. Medido em 375 × 812: Valor pago em 437–488 px (antes 982 px). Os botões Filtrar e Exportar ficam a 811–877 px, logo abaixo da primeira tela (antes a exportação ficava a 2.358 px). Em 320 × 640, o total fica a 462–513 px. |
| Conciliação podia passar a ideia de que não havia pendência | Corrigido | Cada conferência mostra "88 conferem · 1 diferença · 1 sem resposta" e "2 abertas · 0 novas". A mensagem do Conferir agora diz o mesmo. Quando o banco não respondeu, a conferência e a divergência têm "Consultar de novo", com o mesmo período. Quando o banco volta a responder, a falha de comunicação se fecha sozinha. A diferença, se houver, continua aberta. |

### Como o valor volta (decisão de 02/01/2027)

O reembolso volta pelo mesmo meio de pagamento. No Pix, a devolução continua automática pelo banco. No cartão, a Cobranca-API não tem estorno; ela só cancela o link ainda não pago. Por isso o ADM faz o estorno fora do sistema e marca o reembolso como concluído, com o comprovante. As parcelas ficam com a administradora do cartão do comprador. A revisão do reembolso diz isso conforme o meio. No cartão parcelado, avisa também que o valor mostrado não inclui o acréscimo do parcelamento.

## Nível 5

| Sugestão | Situação | O que mudou |
|---|---|---|
| Contestações (chargeback) à parte, sem desconto duplo | Feito | O resumo mostra "Fora do resultado: N pedido(s) contestado(s) no cartão (R$ X)", com link para o chargeback (ou para a lista, quando há mais de um). Mostra também "O pedido contestado sai inteiro dos valores acima; não é reembolso." O valor contestado não entra em Devolvido, e o pedido contestado já não entra em Recebido. Por isso não há desconto duplo. |

## Verificação

- 1.035 testes automatizados passando, com os novos de `tests/test_revisao_ux_34.py`: troca de evento entre abas, evento inexistente, data impossível, intervalo invertido, período sem vendas, rateio com empate, preços diferentes, devolução parcial, colunas do CSV, contestação, prévia do reembolso e contadores da conciliação.
- Varredura das telas como administração e compradora, no computador e no celular: nenhuma rolagem lateral nem erro de JavaScript.
- No navegador: medidas do resumo em 375 × 812, 1366 × 768 e 320 × 640; período invertido com o cursor no campo "Até"; CSV com 31/02/2026 respondendo erro 400 sem anexo; soma ao vivo do reembolso e botão travado depois do clique.
