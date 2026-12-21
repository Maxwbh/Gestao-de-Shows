# HU-054 — Pagamento com cartão de crédito · M · SY

[Índice das HUs](../README.md) · [EP06 — Carrinho, Checkout e Pagamento](README.md)

**Como** comprador, **quero** pagar com cartão em até 12x, **para** caber no meu orçamento.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): o cartão aparece na etapa Pagamento quando está ativo na conta de recebimento para a venda (ingressos ou kits, só no C6). O comprador escolhe de 1x até o máximo configurado e vê, para cada N, a parcela, o acréscimo e o total; acima do "sem juros até", o acréscimo é o da tabela da conta. O pagamento é no link do banco gerado pela Cobranca-API, com `juros_por` = `loja` e `parcelas_fixas` = N; os dados do cartão não passam pela aplicação. Ao voltar do banco, a tela aguarda a confirmação; o link é cancelado quando o prazo para pagar vence.

<a href="../../../imagens/aplicacao/APP-66-pagamento-cartao.png"><img src="../../../imagens/aplicacao/APP-66-pagamento-cartao.png" alt="Pagamento com cartão em 7x" width="720"></a>

<a href="../../../imagens/aplicacao/APP-67-cartao-retorno.png"><img src="../../../imagens/aplicacao/APP-67-cartao-retorno.png" alt="De volta do banco, aguardando a confirmação" width="720"></a>

<a href="../../../imagens/aplicacao/APP-41-conta-de-recebimento.png"><img src="../../../imagens/aplicacao/APP-41-conta-de-recebimento.png" alt="Conta de recebimento com o cartão" width="720"></a>
<!-- /app -->

<!-- telas -->
**Tela no protótipo:** S02 Conta de recebimento · K07 Compra com cartão parcelado

<a href="../../../imagens/prototipo/S02.png"><img src="../../../imagens/prototipo/S02.png" alt="S02 · Conta de recebimento" width="720"></a>

<a href="../../../imagens/prototipo/K07.png"><img src="../../../imagens/prototipo/K07.png" alt="K07 · Compra com cartão parcelado" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S02 Conta de recebimento

<a href="../../../imagens/prototipo-administracao/S02.png"><img src="../../../imagens/prototipo-administracao/S02.png" alt="S02 · Conta de recebimento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Só aparece se o cartão estiver ativo na conta de recebimento para a venda em curso, kit ou ingresso ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)), o que exige o banco único no **C6 Bank** (cartão só por link de pagamento do C6).
- O comprador escolhe as parcelas no checkout, de 1x até o máximo configurado (1 a 12), vendo quais são sem juros (até o "sem juros até", de 0 a 12; padrão 1x a 6x) e quais têm acréscimo (padrão 7x a 12x). Com "sem juros até" 0, todas têm acréscimo.
- Antes de pagar, para cada N o comprador vê o valor da parcela, o acréscimo e o total (CDC): "6× de R$ 13,33 sem juros" ou "7× de R$ 13,02 · total R$ 91,12 (acréscimo de 13,90%)" para um pedido de R$ 80,00, calculado com as taxas do contrato ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)). O botão de pagar mostra o total com acréscimo.
- O pagamento é feito no **link do banco (C6)** gerado pela Cobranca-API, sempre com `juros_por` = `loja` e `parcelas_fixas` = N escolhido; acima do "sem juros até", o valor do link já inclui o acréscimo calculado. Por isso a parcela é escolhida antes, na tela de compra (ver [HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)). O comprador volta ao site por uma página de retorno.
- Dados do cartão nunca passam pelo Gestão de Shows.
- O link é cancelado quando o prazo para pagar expira (padrão 15 minutos, [HU-050](HU-050-reserva-temporaria-no-carrinho.md)) (usuário, 09/12/2026); a confirmação vem pelo aviso de pagamento da Cobranca-API ([HU-121](../EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)).

**Na aplicação** (18/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Pagamento (ingressos) e pedido do kit mostram Pix e Cartão de crédito quando o cartão está ativo para a venda na conta C6; parcelas 1x ao máximo com o texto de cada N ("7× de R$ 13,02 · total R$ 91,12 (acréscimo de 13,90%)") e botão `Pagar R$ X em Nx`; o link sai pela Cobranca-API (`POST /checkout`) com o valor com acréscimo, `juros_por=loja`, parcelas fixas e a página de retorno, idempotente pela referência do pedido; volta à mesma tela, que aguarda o aviso `checkout.atualizado` (confirma pelo id do link e o valor cobrado); link cancelado (`DELETE /checkout/{id}`) quando o prazo vence. Falta testar no sandbox do C6 `parcelas_fixas` com `juros_por=loja`.
