# HU-165 — Aplicar cupons de kit na compra de ingressos · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** comprador que recebeu um cupom de kit, **quero** incluí-lo na tela de compra ao comprar meu ingresso, **para** ter o desconto do kit.

<!-- app -->
**Na aplicação** (22/12/2026, plano de UX D3, [o que já foi desenvolvido](../../../aplicacao/README.md)): o titular vê os códigos em Meus kits e usa `Tenho um cupom` no carrinho. **Um cupom por ingresso, à escolha do comprador:** cada ingresso sem cupom tem `Cupom neste ingresso` (e `Usar <código> neste ingresso` para os códigos já no pedido); o resumo tem `Aplicar a todos os ingressos elegíveis`. O mesmo código entra em vários ingressos até o saldo; cada código mostra em quantos ingressos está, o desconto e "Usa N de M usos restantes · saldo depois da compra: S". `Remover desconto deste ingresso` tira o cupom só daquele ingresso, que não recebe o código de novo por "Aplicar a todos" nem pelo link do cupom; `Remover do pedido` tira o código de todos. Os mesmos controles estão na etapa Pagamento, até gerar o Pix. O total, a economia e "N de M ingressos com desconto" mudam na hora. No exemplo de referência (5 Inteiras de R$ 80,00, 100% em 3 e 20% no 4º), o total é R$ 144,00 com 4 de 5; tirando o 4º, R$ 160,00 com 3 de 5. Na Meia, a recusa é "Cupom não disponível para esta compra: vale só na Inteira". Os usos ficam reservados ao continuar e voltam se a reserva vencer; com total R$ 0,00, a tela passa a `Confirmar ingresso`. **Critério de interface (UX-017, revisão de 28/12/2026):** `Escolher os ingressos` fica junto de `Aplicar a todos os ingressos elegíveis`, com os ingressos sem cupom já marcados (menos os de onde o comprador tirou o cupom); o botão diz em quantos o código vai entrar, e o resultado mostra o alcance e o total ("Agora 4 de 5 ingressos com desconto · total R$ 144,00"). A confirmar com pessoas (CO6). Teste: [`test_cupom_de_kit_na_compra.py`](../../../../app/tests/test_cupom_de_kit_na_compra.py) e [`test_experimentos_ux.py`](../../../../app/tests/test_experimentos_ux.py).

<a href="../../../imagens/aplicacao/APP-61-meus-kits.png"><img src="../../../imagens/aplicacao/APP-61-meus-kits.png" alt="Meus kits com os códigos dos cupons" width="720"></a>

<a href="../../../imagens/aplicacao/APP-23-carrinho-com-cupom.png"><img src="../../../imagens/aplicacao/APP-23-carrinho-com-cupom.png" alt="Carrinho com cupom aplicado por ingresso" width="720"></a>
<!-- /app -->

<!-- telas -->
**Tela no protótipo:** K06 Compra de ingressos

<a href="../../../imagens/prototipo/K06.png"><img src="../../../imagens/prototipo/K06.png" alt="K06 · Comprar com cupom do kit" width="720"></a>

<a href="../../../imagens/prototipo/K07-meia.png"><img src="../../../imagens/prototipo/K07-meia.png" alt="K07 · Cupom de kit na Meia: Cupom não disponível para esta compra" width="720"></a>

<a href="../../../imagens/prototipo/K07-deslogado.png"><img src="../../../imagens/prototipo/K07-deslogado.png" alt="K07 · Cupom do link guardado no carrinho até entrar" width="720"></a>

<a href="../../../imagens/prototipo/K06-gratuito.png"><img src="../../../imagens/prototipo/K06-gratuito.png" alt="K06 · Total R$ 0,00: Confirmar ingresso" width="720"></a>

<a href="../../../imagens/prototipo/K06-varios-cupons.png"><img src="../../../imagens/prototipo/K06-varios-cupons.png" alt="K06 · 3 Inteiras com o mesmo cupom de 100%; total R$ 0,00" width="720"></a>

<a href="../../../imagens/prototipo/K06-esgotado.png"><img src="../../../imagens/prototipo/K06-esgotado.png" alt="K06 · Sábado esgotado, sugestão de domingo" width="720"></a>

<a href="../../../imagens/prototipo/K06-confirmado.png"><img src="../../../imagens/prototipo/K06-confirmado.png" alt="K06 · Compra confirmada: Ver meus ingressos" width="720"></a>

<a href="../../../imagens/prototipo/K06-visitante.png"><img src="../../../imagens/prototipo/K06-visitante.png" alt="K06 · Carrinho do visitante: cupom e continuar pedem login" width="720"></a>

<a href="../../../imagens/prototipo/K06-cinco.png"><img src="../../../imagens/prototipo/K06-cinco.png" alt="K06 · 5 ingressos com 2 cupons: 100% em 3 Inteiras, 20% em 1 e 1 sem cupom; total R$ 144,00" width="720"></a>

No protótipo (revisão de UX, 4ª rodada), `K06-cinco` mostra "4 de 5 ingressos com desconto" junto ao total, o desconto abaixo de cada ingresso e os códigos e saldos recolhidos em `Ver cupons aplicados`; no celular, `Continuar com 5 ingressos` vem logo abaixo do total:

<a href="../../../imagens/prototipo/K06-cinco-celular.png"><img src="../../../imagens/prototipo/K06-cinco-celular.png" alt="K06-cinco no celular: total, 4 de 5 com desconto e Continuar juntos" width="300"></a>

<a href="../../../imagens/prototipo/K06-sem-usos.png"><img src="../../../imagens/prototipo/K06-sem-usos.png" alt="K06 · Cupom de kit sem usos restantes" width="720"></a>

<a href="../../../imagens/prototipo/K06-outro-evento.png"><img src="../../../imagens/prototipo/K06-outro-evento.png" alt="K06 · Cupom de outro evento recusado" width="720"></a>

<a href="../../../imagens/prototipo/K06-ultimo-uso.png"><img src="../../../imagens/prototipo/K06-ultimo-uso.png" alt="K06 · Último uso usado em outro pedido: nada cobrado, ingresso sem o cupom" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
```gherkin
Cenário: Comprar cinco ingressos em um único pedido com quatro cupons
Dada a sessão de domingo disponível e a Inteira a R$ 80,00
Quando o comprador seleciona cinco Inteiras na tela Compra
E aplica o cupom de 100% em três ingressos e o cupom de 20% em um, deixando o quinto ingresso sem cupom
Então o resumo mostra subtotal de R$ 400,00, desconto de R$ 256,00 e total de R$ 144,00
E o pagamento é feito uma única vez pelo saldo do pedido
E, após confirmar o pagamento, são emitidos cinco ingressos e são gastos 3 usos do cupom de 100% e 1 uso do cupom de 20%

Cenário: Comprar ingresso com cupom de valor
Dado a venda de ingressos aberta e a Inteira a R$ 80,00
E um cupom de kit de R$ 70,00, ainda não usado
Quando a compradora escolhe na tela de compra a sessão e 1 Inteira
E inclui o código do cupom no campo "Cupom"
Então o resumo mostra R$ 80,00 − R$ 70,00 = R$ 10,00
E ao confirmar o pagamento o cupom fica "Esgotado" (1 de 1 uso), com o uso vinculado ao pedido e ao participante

Cenário: Comprar ingresso com cupom gratuito do Kit Expressar
Dado um cupom de 100% do Kit Expressar, ainda não usado
Quando o comprador escolhe 1 Inteira (R$ 80,00) de domingo na tela de compra e inclui o cupom
Então o pedido sai por R$ 0,00 e a etapa Pagamento mostra só o resumo e o botão "Confirmar ingresso", sem meio de pagamento
E o ingresso de domingo aparece "Disponível" em Meus ingressos, com "Abrir ingresso"

Cenário: Link do cupom antes da abertura da venda de ingressos
Dado a venda de ingressos agendada para 10/11/2026 10:00
Quando o titular abre o link do cupom em 25/10
Então a tela mostra "A venda de ingressos abre em 10/11/2026 10:00; use o cupom na tela de compra"
E o cupom continua Disponível

Cenário: Link do cupom sem estar logado
Dado um comprador não logado com o link do cupom EXPR26-G4T7K
Quando ele entra na conta
Então volta à tela de compra com o cupom EXPR26-G4T7K preenchido

Cenário: Sessão esgotada
Dado o sábado 19/12 esgotado e o domingo 20/12 com 235 lugares
Quando o comprador abre a compra com um cupom de kit
Então o sábado aparece "Esgotado" e a tela sugere o domingo
E o cupom continua Disponível

Cenário: Cupom de kit na Meia
Dado um cupom do Kit Expressar, ainda não usado
Quando o comprador escolhe 1 Meia na tela de compra e inclui o cupom
Então a tela mostra "Cupom não disponível para esta compra"
E o cupom continua "Disponível"

Cenário: Cupom de kit e cupom comum em ingressos diferentes
Dado o cupom comum "EXPR10-K7P2" aplicado no ingresso 1
Quando o comprador inclui um cupom do Kit Expressar no ingresso 2
Então os dois descontos aparecem no resumo, cada um no seu ingresso

Cenário: Dois cupons no mesmo ingresso
Dado o cupom comum "EXPR10-K7P2" aplicado no ingresso 1
Quando o comprador tenta incluir também um cupom do Kit Expressar no ingresso 1
Então a tela mostra "Cupom não disponível para esta compra"
E o ingresso 1 continua só com "EXPR10-K7P2"

Cenário: Comprar ingresso com cupom de X% do Kit Expressar
Dado um cupom de 20% do Kit Expressar, ainda não usado
Quando a compradora escolhe 1 Inteira (R$ 80,00) na tela de compra e inclui o cupom
Então o resumo mostra R$ 80,00 − 20% = R$ 64,00
```
- **Aplicação individual** (decisão do usuário, 22/12/2026, plano de UX D3): o comprador escolhe em quais ingressos usa o desconto e guarda os usos restantes para outra compra. Um cupom por ingresso; o mesmo código em vários ingressos, até o saldo; opção **Aplicar a todos os ingressos elegíveis**; remover o desconto de um ingresso ou do pedido inteiro; ao remover de um ingresso, o código não volta sozinho para ele; total, economia e saldo de usos atualizados na hora.

```gherkin
Cenário: Escolher em quais ingressos usar os cupons
Dadas cinco Inteiras de R$ 80,00, um cupom de 100% com 3 usos e um cupom de 20% com saldo
Quando o comprador aplica o cupom de 100% a todos os elegíveis e o de 20% só no 4º ingresso
Então o resumo mostra R$ 400,00, desconto de R$ 256,00, total de R$ 144,00 e "4 de 5 ingressos com desconto"
Quando ele remove o desconto do 4º ingresso
Então o total passa a R$ 160,00 e "3 de 5 ingressos com desconto"
E "Aplicar a todos os ingressos elegíveis" não devolve o cupom ao 4º ingresso
```
- **Resumo por cupom** (usuário, 09/12/2026): junto ao resumo, cada código mostra em quantos ingressos está, os usos consumidos e o saldo depois da compra, com **Remover do pedido** (tira o código de todos os ingressos); cada ingresso tem **Remover desconto deste ingresso**. Referências: Sympla (cupom fácil de achar no quadro de ingressos) e Shotgun (desconto junto dos ingressos escolhidos).
- A tela **Compra** atende pedidos com ou sem cupons. Cada ingresso pode receber um cupom elegível distinto ou permanecer sem cupom no mesmo pedido. O link do cupom abre essa tela com o código já preenchido.
- **Compra em 3 etapas** (usuário, 04/12/2026), com o total visível em todas e **Voltar** para editar o pedido:
  1. **Ingressos:** nota "Crianças até 2 anos não pagam e não precisam de ingresso" ([HU-030](../EP04-ingressos/HU-030-tipos-de-ingresso.md)), sessão com disponibilidade, tipo e quantidade, "Tenho um cupom" em cada Inteira e resumo com subtotal, desconto e total (sem taxa de conveniência, decisão do usuário de 11/12/2026); o desconto aparece no resumo assim que o cupom é aplicado. Botão "Continuar com N ingressos".
  2. **Participantes:** nome e e-mail de cada ingresso ([HU-051](../EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md)), com "Usar meus dados" no primeiro e o aviso "Enviaremos cada ingresso para o e-mail do participante". Botão "Ir para pagamento".
  3. **Pagamento:** resumo da política do evento com aceite obrigatório ([HU-019](../EP02-gestao-de-eventos/HU-019-politica-do-evento.md)) (revisão do comprador, 09/12/2026); Pix ou cartão, conforme os meios aceitos ([HU-053](../EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md), [HU-054](../EP06-carrinho-checkout-e-pagamento/HU-054-pagamento-com-cartao-de-credito.md)), com o total visível. Total R$ 0,00: sem meio de pagamento; o botão é **Confirmar ingresso** ([HU-120](../EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md)).
- Confirmado o pagamento, a tela muda para **Compra confirmada** com **Ver meus ingressos** ([HU-060](../EP07-area-do-participante/HU-060-meus-ingressos.md)).
- **Login e carrinho** (usuário, 04/12/2026): o visitante pode escolher a sessão e adicionar ingressos ao carrinho sem entrar. Para **aplicar cupom** ou **continuar** para os participantes e o pagamento, precisa entrar ou criar a conta ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)) e volta à Compra com o carrinho como estava. O carrinho fica gravado na conta e é encontrado ao voltar. O carrinho do visitante não reserva lugar; a reserva começa quando o comprador logado continua da etapa 1 ([HU-050](../EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md)).
- Quem abre o link do cupom sem estar logado entra ou cria a conta e volta à Compra com o cupom preenchido.
- A tela de compra mostra a disponibilidade de cada sessão e, no resumo, Inteira, desconto aplicado e total (matriz de UX do comprador, 04/12/2026).
- **Total R$ 0,00:** a etapa de pagamento só mostra o resumo e o botão **Confirmar ingresso**, sem meio de pagamento; o comprador vai direto ao ingresso pronto ([HU-120](../EP13-confirmacao-emissao-e-entrega/HU-120-confirmar-pedido-gratuito.md), [HU-060](../EP07-area-do-participante/HU-060-meus-ingressos.md)).
- **Cupom recusado na hora de confirmar** (revisão de 09/12/2026): o uso do cupom é reservado de forma atômica (cupom sem limite também vale). Se o último uso foi levado por outra compra, ou o cupom foi pausado, o cupom sai, o resumo mostra o **total recalculado** e o comprador escolhe "Continuar sem o cupom" ou "Remover ingresso". O sistema só confirma sem cobrança se o total recalculado no servidor for R$ 0,00.
- **Sessão esgotada:** a sessão aparece como "Esgotada" e a tela sugere a outra sessão, se tiver lugares (ex.: "Domingo 20/12 tem 235 ingressos disponíveis"). O cupom continua Disponível.
- Quem usa o cupom pode ser o titular do kit ou qualquer pessoa que recebeu o código; o cupom fica vinculado à conta de quem comprou o ingresso.
- Cada uso do cupom vale **1 ingresso Inteira** do espetáculo, em qualquer lugar. O mesmo código entra em vários ingressos do pedido até o saldo, e o resumo mostra quantos usos restam (ex.: "usa 1 de 3 restantes"). Sem saldo: "Este cupom não tem mais usos: Esgotado (5 de 5 usados)." (usuário, 04/12/2026).
- O desconto percentual incide sobre o **preço do ingresso no momento da compra** (usuário, 04/12/2026).
- Mensagens claras para cupom sem usos restantes, expirado, fora do período ou de outro evento.
- Pedido não pago ou expirado devolve os usos ao cupom.
- O participante do ingresso comprado com cupom pode ser diferente do titular do kit.
- O cupom vale para qualquer sessão do evento ([HU-015](../EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)): com mais de uma sessão, quem compra escolhe a sessão na tela de compra.
- Sem reserva de lugar: o titular compra junto com o público e senta em qualquer lugar.
