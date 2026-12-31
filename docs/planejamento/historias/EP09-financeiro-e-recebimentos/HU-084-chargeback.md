# HU-084 — Chargeback · S · NV

[Índice das HUs](../README.md) · [EP09 — Financeiro e Recebimentos](README.md)

**Como** financeiro, **quero** ser notificado de chargebacks e ter o ingresso bloqueado automaticamente, **para** reduzir prejuízo.

<!-- app -->
**Na aplicação** (21/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): registro manual em `Financeiro › Chargebacks` (a Cobranca-API não avisa chargeback): bloqueia o pedido, os ingressos sem entrada e os cupons do kit, avisa o Administrador e o Financeiro por e-mail e registra o resultado; ganha restaura, perdida devolve os lugares à venda.

<a href="../../../imagens/aplicacao/APP-145-chargeback-aberto.png"><img src="../../../imagens/aplicacao/APP-145-chargeback-aberto.png" alt="Chargeback em contestação" width="720"></a>
<!-- /app -->
