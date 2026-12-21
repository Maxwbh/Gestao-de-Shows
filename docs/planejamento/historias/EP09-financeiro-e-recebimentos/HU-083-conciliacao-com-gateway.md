# HU-083 — Conciliação com gateway · S · NV

[Índice das HUs](../README.md) · [EP09 — Financeiro e Recebimentos](README.md)

**Como** financeiro da produtora, **quero** conciliar automaticamente pedidos com as transações do banco (conciliação da Cobranca-API), **para** identificar divergências.

<!-- app -->
**Na aplicação** (21/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Financeiro › Conciliação` confere as cobranças do período com a Cobranca-API (Pix com valor; cartão só pela situação, porque o link não traz o valor) e os Pix recebidos sem pedido; divergências abertas e resolvidas, sem duplicar; conferência automática do dia anterior com e-mail ao Financeiro.

<a href="../../../imagens/aplicacao/APP-143-conciliacao.png"><img src="../../../imagens/aplicacao/APP-143-conciliacao.png" alt="Conciliação com divergências abertas" width="720"></a>
<!-- /app -->

<!-- telas -->
**Tela no protótipo:** F03 Conciliação

<a href="../../../imagens/prototipo/F03.png"><img src="../../../imagens/prototipo/F03.png" alt="F03 · Conciliação" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): F03 Conciliação

<a href="../../../imagens/prototipo-administracao/F03.png"><img src="../../../imagens/prototipo-administracao/F03.png" alt="F03 · Conciliação (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Confere pedido × pagamento no banco: valor pago e situação.
- Taxas do cartão e líquido do banco ficam fora do produto (usuário, 04/12/2026).
