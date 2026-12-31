# HU-052 — Aplicar cupom · M · SY

[Índice das HUs](../README.md) · [EP06 — Carrinho, Checkout e Pagamento](README.md)

**Como** comprador, **quero** aplicar um ou vários cupons de desconto antes de finalizar a compra ou na finalização, **para** pagar menos.

<!-- telas -->
**Telas no protótipo:** B10 Carrinho, K06 Compra

<a href="../../../imagens/prototipo/B10.png"><img src="../../../imagens/prototipo/B10.png" alt="B10 · Cupons diferentes em ingressos diferentes, com faixa" width="720"></a>

<a href="../../../imagens/prototipo/B10-outro-evento.png"><img src="../../../imagens/prototipo/B10-outro-evento.png" alt="B10-outro-evento · Cupom que não vale para o evento do ingresso" width="720"></a>

<a href="../../../imagens/prototipo/K06-cinco.png"><img src="../../../imagens/prototipo/K06-cinco.png" alt="K06-cinco · 5 ingressos com 2 cupons" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Tenho um cupom` no carrinho aplica o código em cada ingresso elegível sem cupom (um por ingresso), mostra o desconto por ingresso e "Cupom X aplicado a N ingressos" com `Remover`. Visitante: "Entre para usar cupom" e o código volta preenchido. Se o cupom esgotar antes de continuar, ele sai do carrinho com o motivo e o novo total. Falta `Tenho um cupom` também no Pagamento. Junto ao total, "N de M ingressos com desconto"; os cupons aplicados, com Remover, ficam recolhidos em `Ver cupons aplicados (N)`; o desconto continua abaixo de cada ingresso. Em 18/12/2026 (lote 4): `Tenho um cupom` passou para dentro do Resumo, acima do total; o erro aparece junto do campo, com o código digitado mantido.

<a href="../../../imagens/aplicacao/APP-23-carrinho-com-cupom.png"><img src="../../../imagens/aplicacao/APP-23-carrinho-com-cupom.png" alt="Carrinho com o cupom em 2 ingressos" width="720"></a>

Desde 17/12/2026, `Tenho um cupom` também na etapa Pagamento, abaixo do resumo, até gerar o Pix: aplicar reserva os usos e atualiza o total; `Remover` devolve os usos. Reserva vencida devolve os usos ao cupom.

Desde 22/12/2026 (plano de UX D3, [HU-165](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)), o comprador escolhe o ingresso do cupom no carrinho e no Pagamento. Cada ingresso tem `Cupom neste ingresso`, `Usar <código> neste ingresso` e `Remover desconto deste ingresso`. O resumo tem `Aplicar a todos os ingressos elegíveis`, `Remover do pedido` e "N de M ingressos com desconto". O ingresso de onde o cupom saiu fica marcado e não recebe o código por "Aplicar a todos", nem ao continuar para o pedido, nem ao voltar ao carrinho. Testes: [`test_compra.test_escolher_o_ingresso_do_cupom_no_pagamento`](../../../../app/tests/test_compra.py) e [`test_cupom_de_kit_na_compra`](../../../../app/tests/test_cupom_de_kit_na_compra.py).

<a href="../../../imagens/aplicacao/APP-25-pagamento.png"><img src="../../../imagens/aplicacao/APP-25-pagamento.png" alt="Pagamento com Tenho um cupom" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Mensagem clara para cupom inválido, expirado ou esgotado.
- Desconto aplicado apenas aos ingressos elegíveis.
- Cupom de kit na Meia, ou segundo cupom no mesmo ingresso: "Cupom não disponível para esta compra" ([HU-164](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)).
- **Onde aplicar** (usuário, 09/12/2026): "Tenho um cupom" em cada ingresso, na etapa Ingressos (antes de continuar), e de novo na finalização, antes de pagar. O resumo é atualizado assim que o código é aplicado. Referências de mercado: Sympla e Eventbrite (no quadro de ingressos), Shotgun (abaixo dos itens escolhidos, antes de pagar).
- **Exige login** (usuário, 09/12/2026): o visitante vê "Entre para usar cupom" e volta com o carrinho e o código preenchido ([HU-165](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).
- **Um cupom por ingresso, vários por pedido** (usuário, 09/12/2026): cada ingresso recebe no máximo um cupom, e ingressos diferentes podem ter cupons diferentes. O pedido pode ter ingressos de sessões e eventos diferentes; cada cupom só vale nos ingressos dos eventos em que foi criado ([HU-132](../EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md)).
- Ao aplicar, a tela mostra o desconto de cada ingresso; com faixas, o desconto depende da vaga ([HU-132](../EP10-marketing-e-comunicacao/HU-132-regras-de-uso-do-cupom.md)). O uso só é reservado ao continuar para o pagamento; se o saldo ou a faixa acabar nesse meio-tempo, o carrinho é mantido e o comprador vê o motivo e o novo total antes de continuar.

```gherkin
Cenário: Cupons diferentes em ingressos diferentes
Dado o cupom "DESCONTO100" com 3 usos a 100% e o cupom "DESCONTO20" com 20% sem limite
E a Inteira a R$ 80,00, sem taxa
Quando o comprador aplica "DESCONTO100" no ingresso 1 e "DESCONTO20" no ingresso 2
Então o resumo mostra − R$ 80,00 no ingresso 1, − R$ 16,00 no ingresso 2 e total R$ 64,00
```
