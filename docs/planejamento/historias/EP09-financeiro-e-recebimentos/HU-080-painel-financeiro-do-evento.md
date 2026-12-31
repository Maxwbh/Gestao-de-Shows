# HU-080 — Painel financeiro do evento · M · SY

[Índice das HUs](../README.md) · [EP09 — Financeiro e Recebimentos](README.md)

**Como** produtor/financeiro, **quero** ver o resultado financeiro por evento, **para** acompanhar o caixa.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Financeiro › Recebimentos`, por evento e período de pagamento. Mostra receita bruta, descontos, pagos (ingressos e kits separados, com o acréscimo do cartão), reembolsos concluídos e pendentes e o **valor pago** (pagos − reembolsos); por meio de pagamento e por tipo de ingresso (tipo de entrada, com cupom, cupom de kit, cortesia, kits). Pedido com vários eventos: cada evento soma só os seus itens. Taxas do banco: extrato. CSV na lista de pedidos.

<a href="../../../imagens/aplicacao/APP-91-recebimentos.png"><img src="../../../imagens/aplicacao/APP-91-recebimentos.png" alt="Recebimentos e resultado do evento" width="720"></a>
<!-- /app -->

<!-- telas -->
**Tela no protótipo:** F01 Recebimentos e resultado

<a href="../../../imagens/prototipo/F01.png"><img src="../../../imagens/prototipo/F01.png" alt="F01 · Recebimentos e resultado" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): F01 Recebimentos

<a href="../../../imagens/prototipo-administracao/F01.png"><img src="../../../imagens/prototipo-administracao/F01.png" alt="F01 · Recebimentos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Valores pagos pelos compradores (ingressos e kits separados), descontos (cupons e kits), reembolsos e **valor pago** (pagos − reembolsos).
- O caixa mostra sempre o valor pago (usuário, 04/12/2026). Taxas e descontos do banco vêm do extrato do banco e não entram no produto.
- Por meio de pagamento (Pix, cartão, boleto) e por tipo de ingresso (Inteira, Meia, cupom de kit, cortesia).
- Pedido com ingressos de vários eventos: cada evento soma só os seus ingressos (preço, desconto e taxa por ingresso).
- Filtro por período; exportação CSV.
