# HU-112 — Regras de venda · M · NV

[Índice das HUs](../README.md) · [EP12 — Administração do sistema e LGPD](README.md)

**Como** administrador do sistema, **quero** definir as regras padrão de venda, **para** que todos os eventos sigam as mesmas regras sem configurar de novo.

<!-- telas -->
**Tela no protótipo:** S03 Regras de venda

<a href="../../../assets/telas/S03.png"><img src="../../../assets/telas/S03.png" alt="S03 · Regras de venda" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao.html)): S03 Regras de venda

<a href="../../../assets/telas/adm/S03.png"><img src="../../../assets/telas/adm/S03.png" alt="S03 · Regras de venda (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Tempo de reserva do carrinho: padrão 5 min**, configurável (5, 10, 15 ou 30 min). A cobrança Pix expira junto com a reserva e o link de cartão é cancelado quando ela expira. Boleto segue a [HU-057](../EP06-carrinho-checkout-e-pagamento/HU-057-pagamento-via-boleto.md).
- Limite padrão de ingressos por pedido (padrão 6). Não há limite por CPF (usuário, 04/12/2026).
- Prazo padrão de reembolso por arrependimento: 7 dias da compra (CDC art. 49), não pode ser menor.
- Taxa de conveniência fica no cadastro da produtora ([HU-003](../EP01-contas-e-permissoes/HU-003-dados-da-produtora.md)); meios de pagamento e parcelas, na conta de recebimento ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)).
- O evento herda os padrões; o produtor pode mudar no evento o que estiver marcado como "pode mudar no evento".
- Mudanças valem para pedidos novos; pedidos em andamento seguem a regra de quando começaram. Fica na auditoria.
