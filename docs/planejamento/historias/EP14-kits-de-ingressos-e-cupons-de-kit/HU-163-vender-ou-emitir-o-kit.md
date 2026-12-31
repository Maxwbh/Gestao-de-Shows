# HU-163 — Vender ou emitir o kit · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** administrador, **quero** vender o kit ao público pelo checkout, **para** que o comprador receba os cupons logo após o pagamento.

<!-- telas -->
**Tela no protótipo:** K04 Kits na página do evento (versão anterior; desde 30/12/2026 os kits ficam na vitrine de kits, [HU-197](HU-197-vitrine-de-kits.md))

<a href="../../../imagens/prototipo/K04.png"><img src="../../../imagens/prototipo/K04.png" alt="K04 · Kits na página do evento" width="720"></a>

<a href="../../../imagens/prototipo/K04-aguardando.png"><img src="../../../imagens/prototipo/K04-aguardando.png" alt="K04 · Kit aguardando pagamento" width="720"></a>

<a href="../../../imagens/prototipo/K04-confirmado.png"><img src="../../../imagens/prototipo/K04-confirmado.png" alt="K04 · Kit pago: Ver meus cupons" width="720"></a>

<a href="../../../imagens/prototipo/K01-emitir.png"><img src="../../../imagens/prototipo/K01-emitir.png" alt="K01 · Emitir kit sem cobrança para a conta do comprador" width="720"></a>

<a href="../../../imagens/prototipo/K01-emitir-sem-conta.png"><img src="../../../imagens/prototipo/K01-emitir-sem-conta.png" alt="K01 · E-mail sem conta de comprador" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Emitir sem cobrança` na aba Kits: pelo e-mail da conta de comprador (sem conta, a tela pede para a pessoa criar a conta), confirmação, pedido de kit confirmado por R$ 0,00 com quem emitiu, 1 kit do estoque, cupons gerados e e-mail ao titular; conta como vendido ("1 de 30 vendidos (1 sem cobrança)"). No pagamento confirmado de um pedido de kit os cupons também são gerados, uma vez só. Na vitrine de kits (`/VendaKit/` desde 30/12/2026; antes, na página do evento), `Comprar kit` (logado) separa os kits do estoque e cria o pedido de kit com o aceite das regras; o pagamento é por Pix (desde 18/12/2026 também por cartão, pelo link do banco), com "Aguardando pagamento" e o prazo; vencido ou cancelado, o kit volta ao estoque. Pago, os cupons são gerados e a tela oferece `Ver meus cupons`.

<a href="../../../imagens/aplicacao/APP-59-kit-pix.png"><img src="../../../imagens/aplicacao/APP-59-kit-pix.png" alt="Pix do kit" width="720"></a> <a href="../../../imagens/aplicacao/APP-60-kit-pago.png"><img src="../../../imagens/aplicacao/APP-60-kit-pago.png" alt="Kit pago" width="720"></a> <a href="../../../imagens/aplicacao/APP-56-kit-emitir.png"><img src="../../../imagens/aplicacao/APP-56-kit-emitir.png" alt="Emitir kit sem cobrança" width="720"></a> <a href="../../../imagens/aplicacao/APP-54-kits-do-evento.png"><img src="../../../imagens/aplicacao/APP-54-kits-do-evento.png" alt="Kits do evento" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- O kit aparece na venda de kits (`/VendaKit/`, [HU-197](HU-197-vitrine-de-kits.md); até 30/12/2026, em "Kits e pacotes" na página do evento); o comprador paga o preço do kit pelo checkout normal, com os meios aceitos para kits ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md), [HU-053](../EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md), [HU-054](../EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md); boleto na Release 2). Os cupons são gerados quando o pagamento é confirmado.
- O comprador precisa estar logado ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)); os dados do titular (nome, CPF, e-mail) vêm da conta.
- O administrador também pode emitir um kit sem cobrança para a conta de um comprador (cortesia via kit, [HU-035](../EP04-ingressos/HU-035-cortesias.md)).
- A reserva do kit segue o tempo de reserva do carrinho ([HU-050](../EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md)): o kit fica separado do estoque durante a reserva e, depois de gerado o Pix ou o link do cartão, pelo **prazo para pagar (15 minutos)**; se o prazo acabar, volta ao estoque e o Pix ou o link é cancelado (revisão do comprador, 09/12/2026).
- Com o pagamento pendente, o pedido do kit aparece como **Aguardando pagamento**, com o prazo do Pix ou do link. Confirmado, a tela oferece **Ver meus cupons**, que abre "Meus kits" ([HU-164](HU-164-cupons-do-kit.md)) (matriz de UX do comprador, 04/12/2026).
- O titular do kit recebe um e-mail com os cupons e o acesso à área "Meus kits".
- Kit cancelado/estornado invalida os usos restantes dos seus cupons; ingressos já comprados com cupom seguem a política de cancelamento ([HU-063](../EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md)). O comprador só pede reembolso do kit se nenhum uso foi feito ([HU-082](../EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)).
