# HU-063 — Solicitar cancelamento/reembolso · M · NV

[Índice das HUs](../README.md) · [EP07 — Área do Participante](README.md)

**Como** comprador, **quero** solicitar o cancelamento de um pedido dentro do prazo legal/política, **para** receber meu dinheiro de volta.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Cancelar ingresso` em Meus ingressos e `Cancelar o kit` em Meus kits. O comprador escolhe os ingressos e confere antes de confirmar: até 7 dias depois da compra e até 48 horas antes da sessão (as duas regras ficam nas regras de venda), o cancelamento é feito na hora, com devolução do valor pago (Pix pela Cobranca-API; cartão feito pela produtora no banco); fora disso, o pedido vai para análise e o comprador recebe a resposta por e-mail. Ingresso usado ou de sessão que já passou não cancela. O lugar volta à venda e o uso do cupom volta se a venda de ingressos estiver aberta. Kit só inteiro e sem nenhum uso dos cupons.

<a href="../../../imagens/aplicacao/APP-78-cancelar-ingressos.png"><img src="../../../imagens/aplicacao/APP-78-cancelar-ingressos.png" alt="Cancelar ingressos" width="720"></a>

<a href="../../../imagens/aplicacao/APP-79-cancelar-revisao.png"><img src="../../../imagens/aplicacao/APP-79-cancelar-revisao.png" alt="Revisão do cancelamento" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Dentro de 7 dias da compra (CDC art. 49) e respeitando o prazo mínimo antes do evento definido na política: reembolso automático.
- Fora do prazo: solicitação vai para análise do produtor.
- Ingressos cancelados retornam ao estoque.
- Kit: só reembolsa se nenhum uso dos cupons do kit foi feito ([HU-082](../EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)).
- No reembolso por arrependimento (7 dias da compra), o comprador recebe de volta o valor pago; não há taxa de conveniência ([HU-055](../EP06-carrinho-checkout-e-pagamento/HU-055-taxa-de-conveniencia.md), usuário, 11/12/2026).
- Ingresso comprado com cupom de kit (R$ 0,00 ou com desconto): ao cancelar, o uso volta ao cupom se a venda de ingressos ainda estiver aberta ([HU-082](../EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)) (revisão do comprador, 09/12/2026).
