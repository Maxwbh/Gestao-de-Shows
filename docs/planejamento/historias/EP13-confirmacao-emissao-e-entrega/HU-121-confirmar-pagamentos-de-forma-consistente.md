# HU-121 — Confirmar pagamentos de forma consistente · M · NV

[Índice das HUs](../README.md) · [EP13 — Confirmação, emissão e entrega](README.md)

**Como** responsável financeiro, **quero** que o sistema valide e processe as confirmações do provedor uma única vez, **para** impedir conciliação ou emissão de ingressos em duplicidade.

**Critérios de aceite**
- A confirmação é autenticada e vinculada ao pedido, com conferência de identificador, valor e moeda. Divergências ficam registradas para análise e não habilitam a emissão.
- Notificações duplicadas ou fora de ordem preservam a confirmação já processada e geram, no máximo, um ingresso por unidade comprada.
- A confirmação de pagamento e o consumo da reserva preservam a capacidade mesmo quando concorrem com o vencimento da reserva ([HU-050](../EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md)).
- Pagamento aprovado após a liberação da reserva entra em fila de resolução financeira, sem emissão automática. O comprador vê o status e a operação tem histórico para concluir o reembolso pela [HU-082](../EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md).
