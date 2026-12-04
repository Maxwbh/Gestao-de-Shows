# HU-120 — Confirmar pedido gratuito · M · OD/NV

[Índice das HUs](../README.md) · [EP13 — Confirmação, emissão e entrega](README.md)

**Como** comprador, **quero** concluir um pedido com total de R$ 0,00, **para** receber meus ingressos sem uma etapa de pagamento.

**Critérios de aceite**
- O fluxo exige uma reserva vigente e os dados obrigatórios do participante ([HU-050](../EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md) e [HU-051](../EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md)).
- A confirmação consome a reserva uma única vez e dispara a emissão da [HU-056](../EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md). Uma repetição da solicitação devolve o mesmo pedido confirmado.
- Caso a reserva tenha expirado, o pedido fica sem confirmação e o comprador pode iniciar uma nova reserva conforme a disponibilidade.
- O relatório registra a quantidade emitida e valor recebido igual a zero.
