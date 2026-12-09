# HU-055 — Taxa de conveniência (opcional) · M · SY

[Índice das HUs](../README.md) · [EP06 — Carrinho, Checkout e Pagamento](README.md)

**Como** produtor, **quero** escolher se cobro uma taxa de conveniência do comprador, **para** cobrir custos de venda online. Como não há repasse, a taxa, se cobrada, é receita da própria produtora.

<!-- telas -->
**Tela no protótipo:** S01 Produtora e taxa de conveniência

<a href="../../../assets/telas/S01.png"><img src="../../../assets/telas/S01.png" alt="S01 · Produtora e taxa de conveniência" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao.html)): S01 Produtora

<a href="../../../assets/telas/adm/S01.png"><img src="../../../assets/telas/adm/S01.png" alt="S01 · Produtora (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Configurada no cadastro da produtora ([HU-003](../EP01-contas-e-permissoes/HU-003-dados-da-produtora.md)): **Não cobrar (padrão)**, **R$ por ingresso** ou **% sobre o preço do ingresso**. Cada evento pode mudar o padrão.
- Sem taxa, nenhuma tela do comprador mostra a linha de taxa.
- Eventos gratuitos, cortesias e ingressos comprados com cupom de kit não cobram taxa.
- Com taxa, ela é exibida discriminada no resumo do pedido e devolvida no cancelamento do evento e em qualquer reembolso por arrependimento (7 dias da compra) (usuário, 09/12/2026). Referência: multa do Procon-MG ao Sympla por reter a taxa no arrependimento (notícia de 10/02/2026).
