# HU-120 — Confirmar pedido gratuito · M · OD/NV

[Índice das HUs](../README.md) · [EP13 — Confirmação, emissão e entrega](README.md)

**Como** comprador, **quero** concluir um pedido com total de R$ 0,00, **para** receber meus ingressos sem uma etapa de pagamento.

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Total de R$ 0,00 (ingresso gratuito ou cupom de 100%): `Confirmar ingresso`, sem meio de pagamento; o pedido e os ingressos em Emitindo são gravados na mesma transação, e repetir devolve o mesmo pedido. A 3ª etapa se chama Confirmação (título e indicador de etapas), não Pagamento; o aceite da política vem antes do botão na ordem de leitura e de teclado (protótipo `K06-gratuito`).

<a href="../../../imagens/aplicacao/APP-64-confirmar-ingresso-gratuito.png"><img src="../../../imagens/aplicacao/APP-64-confirmar-ingresso-gratuito.png" alt="Pagamento de pedido gratuito com Confirmar ingresso" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- O total é recalculado no servidor ao confirmar, com os cupons cujo uso foi reservado. Se algum cupom for recusado e o total passar de R$ 0,00, o pedido não é confirmado: o comprador volta ao carrinho com o total atualizado (revisão de 09/12/2026).
- A confirmação grava o pedido confirmado e os ingressos em "Emitindo" na mesma transação; a emissão segue em segundo plano e é retomada se falhar ([HU-122](HU-122-recuperar-falhas-de-emissao-e-entrega.md)).
- O fluxo exige uma reserva vigente e os dados obrigatórios do participante ([HU-050](../EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) e [HU-051](../EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md)).
- A confirmação consome a reserva uma única vez e dispara a emissão da [HU-056](../EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md). Uma repetição da solicitação devolve o mesmo pedido confirmado.
- Caso a reserva tenha expirado, o pedido fica sem confirmação e o comprador pode iniciar uma nova reserva conforme a disponibilidade.
- O relatório registra a quantidade emitida e valor recebido igual a zero.
