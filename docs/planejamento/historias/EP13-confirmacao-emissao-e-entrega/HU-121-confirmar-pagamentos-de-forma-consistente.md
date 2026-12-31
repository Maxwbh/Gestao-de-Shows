# HU-121 — Confirmar pagamentos de forma consistente · M · NV

[Índice das HUs](../README.md) · [EP13 — Confirmação, emissão e entrega](README.md)

**Como** responsável financeiro, **quero** que o sistema valide e processe as confirmações do provedor uma única vez, **para** impedir conciliação ou emissão de ingressos em duplicidade.

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Aviso do banco em `/pagamentos/aviso/pix/`, com HMAC-SHA256 no cabeçalho `X-Assinatura`; sem assinatura válida nada é gravado, e o mesmo aviso repetido devolve o resultado anterior. A emissão começa só depois do commit da confirmação; se a fila estiver fora do ar, a confirmação vale e o worker retoma a emissão.

<a href="../../../imagens/aplicacao/APP-27-compra-confirmada.png"><img src="../../../imagens/aplicacao/APP-27-compra-confirmada.png" alt="Compra confirmada" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- A confirmação é autenticada e vinculada ao pedido, com conferência de identificador, valor e moeda. Divergências ficam registradas para análise e não habilitam a emissão.
- Notificações duplicadas ou fora de ordem preservam a confirmação já processada e geram, no máximo, um ingresso por unidade comprada.
- A confirmação de pagamento e o consumo da reserva preservam a capacidade mesmo quando concorrem com o vencimento da reserva ([HU-050](../EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md)).
- **Confirmação × expiração (revisão de 09/12/2026):** cada mudança de estado do pedido é um UPDATE condicional na linha do pedido (`situacao = 'aguardando'` para confirmar; `situacao IN (reservado, aguardando)` e prazo vencido para expirar). Quando as duas acontecem ao mesmo tempo, o banco faz a segunda esperar a primeira e reavaliar o estado: só uma vence. Quem decide é o estado gravado, não o relógio (decisão do usuário, 09/12/2026): aviso que chega com o pedido ainda aguardando confirma, mesmo segundos depois do prazo, porque os lugares ainda estão reservados; depois de gravada a expiração, o aviso vai para "pago após expirar". A expiração só devolve lugares e usos de cupom se venceu.
- **Aviso na mesma transação:** o registro do aviso (`AvisoPagamento`), a transição do pedido, a cobrança paga, os cupons confirmados e os ingressos "emitindo" são gravados juntos. Falha em qualquer passo desfaz tudo e a resposta é erro, para a Cobranca-API reenviar. Reenvio do mesmo aviso devolve o resultado já gravado; outro aviso para um pedido já confirmado fica como "duplicado" e não emite de novo.
- Testado com duas conexões ao PostgreSQL em paralelo (`app/tests/test_pagamento.py`).
```gherkin
Cenário: Pagamento e expiração ao mesmo tempo
  Dado um pedido aguardando pagamento com o prazo vencido há 1 segundo
  Quando o aviso de pagamento e a expiração são processados ao mesmo tempo
  Então só um deles muda o pedido
  E se o aviso gravou primeiro, o pedido fica confirmado e o lugar continua reservado
  E se a expiração gravou primeiro, o lugar é devolvido uma vez e o pedido fica "pago após expirar", sem ingresso
```
- Pagamento aprovado após a liberação da reserva entra em fila de resolução financeira, sem emissão automática. O comprador vê o status e a operação tem histórico para concluir o reembolso pela [HU-082](../EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md).
