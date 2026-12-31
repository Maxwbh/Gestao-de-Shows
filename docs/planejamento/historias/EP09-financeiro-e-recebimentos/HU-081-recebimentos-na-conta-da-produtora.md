# HU-081 — Recebimentos na conta da produtora · M · NV

[Índice das HUs](../README.md) · [EP09 — Financeiro e Recebimentos](README.md)

**Como** produtor/financeiro, **quero** acompanhar os valores pagos pelos compradores, **para** controlar o caixa.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): a lista Recebimentos por pedido mostra comprador, **CPF completo**, meio (Pix, Cartão Nx), data do pagamento, valor pago pelo evento e situação. `Exportar CSV` por evento e período, com auditoria. Não há repasse, líquido de taxas nem parcelas futuras.

<a href="../../../imagens/aplicacao/APP-91-recebimentos.png"><img src="../../../imagens/aplicacao/APP-91-recebimentos.png" alt="Recebimentos por pedido" width="720"></a>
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
- O pagamento cai direto na conta da produtora pelo banco (Cobranca-API); não há repasse nem calendário de repasse.
- Por pedido: comprador, **CPF completo**, valor pago, meio de pagamento e data do pagamento. O CPF aparece sem máscara nesta lista e no CSV, para a prestação de contas da Lei Rouanet (usuário, 09/12/2026).
- O produto não calcula o líquido das taxas nem as parcelas futuras do cartão; isso fica no extrato do banco.
- Exportação CSV por período e por evento.
