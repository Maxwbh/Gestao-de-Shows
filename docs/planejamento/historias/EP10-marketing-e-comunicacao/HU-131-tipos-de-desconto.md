# HU-131 — Tipos de desconto · M · SY

[Índice das HUs](../README.md) · [EP10 — Marketing e Comunicação](README.md)

**Como** produtor, **quero** escolher o tipo de desconto do cupom, **para** montar promoções diferentes.

<!-- telas -->
**Tela no protótipo:** C02 Cupom rápido

<a href="../../../imagens/prototipo/C02.png"><img src="../../../imagens/prototipo/C02.png" alt="C02 · Cupom rápido" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (18/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): os quatro tipos no formulário do cupom: % por ingresso, R$ por ingresso, R$ por pedido (o valor é dividido entre os ingressos do pedido e nunca deixa o total negativo; um uso por pedido) e Ingresso gratuito (100%).

<a href="../../../imagens/aplicacao/APP-69-cupom-novo.png"><img src="../../../imagens/aplicacao/APP-69-cupom-novo.png" alt="Tipos de desconto no novo cupom" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Tipos: **percentual**, **valor fixo por ingresso**, **valor fixo por pedido** e **ingresso gratuito**.
- O preço final de um ingresso nunca fica negativo.
- Um resumo em linguagem natural é exibido ao salvar (ex.: "10% de desconto na Inteira, até 50 usos, válido até 20/12").
