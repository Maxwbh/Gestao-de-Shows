# HU-112 — Regras de venda · M · NV

[Índice das HUs](../README.md) · [EP12 — Administração do sistema e LGPD](README.md)

**Como** administrador do sistema, **quero** definir as regras padrão de venda, **para** que todos os eventos sigam as mesmas regras sem configurar de novo.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Configurações › Regras de venda` com reserva do carrinho (5/10/15/30 min), prazo para pagar (10/15/30 min), limite padrão por pedido (herdado por cada ingresso novo e ajustável no evento), arrependimento de no mínimo 7 dias e reembolso automático até N horas antes. Vale para pedidos novos: cada pedido guarda na compra o arrependimento, o cancelamento automático e a correção de participantes (decisão B7, 22/12/2026); auditoria só com o que mudou.

<a href="../../../imagens/aplicacao/APP-94-regras-de-venda.png"><img src="../../../imagens/aplicacao/APP-94-regras-de-venda.png" alt="Regras de venda" width="720"></a>
<!-- /app -->

<!-- telas -->
**Tela no protótipo:** S03 Regras de venda

<a href="../../../imagens/prototipo/S03.png"><img src="../../../imagens/prototipo/S03.png" alt="S03 · Regras de venda" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S03 Regras de venda

<a href="../../../imagens/prototipo-administracao/S03.png"><img src="../../../imagens/prototipo-administracao/S03.png" alt="S03 · Regras de venda (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Tempo de reserva do carrinho: padrão 5 min**, configurável (5, 10, 15 ou 30 min). Depois de gerado o Pix ou o link do cartão, vale o **prazo para pagar: padrão 15 min**, configurável (10, 15 ou 30 min) (usuário, 09/12/2026).
- Limite padrão de ingressos por pedido (padrão 6). Não há limite por CPF (usuário, 04/12/2026).
- Prazo padrão de reembolso por arrependimento: 7 dias da compra (CDC art. 49), não pode ser menor.
- Meios de pagamento e parcelas, na conta de recebimento ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)).
- O evento herda os padrões; o produtor pode mudar no evento o que estiver marcado como "pode mudar no evento".
- Mudanças valem para pedidos novos; pedidos em andamento seguem a regra de quando começaram, e pedidos pagos mantêm o arrependimento, o cancelamento e a correção da data da compra (B7, 22/12/2026). Fica na auditoria.
