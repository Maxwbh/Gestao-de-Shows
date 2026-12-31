# HU-050 — Reserva temporária no carrinho · M · SY/NV

[Índice das HUs](../README.md) · [EP06 — Carrinho, Checkout e Pagamento](README.md)

**Como** comprador, **quero** que os ingressos escolhidos fiquem reservados por um tempo durante o checkout, **para** não perdê-los enquanto pago.

<!-- telas -->
**Tela no protótipo:** S03 Regras de venda

<a href="../../../imagens/prototipo/S03.png"><img src="../../../imagens/prototipo/S03.png" alt="S03 · Regras de venda" width="720"></a>

<a href="../../../imagens/prototipo/K06-participantes.png"><img src="../../../imagens/prototipo/K06-participantes.png" alt="K06 · Lugares reservados com contador" width="720"></a>

<a href="../../../imagens/prototipo/B10.png"><img src="../../../imagens/prototipo/B10.png" alt="B10 · Carrinho com ingressos do Festival e do Recital, um só pagamento" width="720"></a>

<a href="../../../imagens/prototipo/B10-politica.png"><img src="../../../imagens/prototipo/B10-politica.png" alt="B10-politica · Aceite da política de cada evento do pedido" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Carrinho do visitante (na sessão do navegador) e da conta, sem reservar lugar. `Continuar` reserva todos os ingressos de uma vez pelo prazo das regras de venda (5 min por padrão), com contagem regressiva; `Voltar ao carrinho` desfaz a reserva. O worker expira reservas e Pix vencidos a cada minuto e a tela mostra "Sua reserva expirou", com a opção de pôr os ingressos de novo no carrinho.

<a href="../../../imagens/aplicacao/APP-23-carrinho-com-cupom.png"><img src="../../../imagens/aplicacao/APP-23-carrinho-com-cupom.png" alt="Carrinho com cupom" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S03 Regras de venda

<a href="../../../imagens/prototipo-administracao/S03.png"><img src="../../../imagens/prototipo-administracao/S03.png" alt="S03 · Regras de venda (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
```gherkin
Dado que selecionei 2 ingressos disponíveis
Quando inicio o checkout
Então os 2 ingressos ficam reservados por 5 minutos (configurável nas regras de venda, HU-112)
E vejo um contador regressivo
E se o tempo expirar os ingressos voltam ao estoque e sou informado
```
- Controle de concorrência: nunca vender acima da capacidade (sem overbooking).
- O checkout começa quando o comprador **logado** sai da etapa Ingressos ("Continuar com N ingressos", [HU-165](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)). O carrinho do visitante e o carrinho gravado não reservam lugar; o resumo avisa "Os lugares só ficam reservados ao continuar, por 5 min" (usuário, 04/12/2026).
- **Várias sessões e eventos** (usuário, 09/12/2026): o carrinho é um por conta e aceita ingressos de sessões diferentes, do mesmo evento ou de eventos diferentes, pagos num só pedido. Na finalização, o comprador aceita a política de cada evento do pedido ([HU-019](../EP02-gestao-de-eventos/HU-019-politica-do-evento.md)), e cada sessão reserva os seus lugares.
- Ao voltar a um carrinho gravado, a disponibilidade e os preços são conferidos de novo; ingresso que esgotou é indicado antes de continuar.
- **Prazo para pagar separado da reserva** (usuário, 09/12/2026): a reserva de 5 min vale até o comprador gerar o Pix ou o link do cartão. A partir daí ele tem **15 minutos para pagar** (configurável na [HU-112](../EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md)), e os ingressos continuam reservados nesse prazo.
