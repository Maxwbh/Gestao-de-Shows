# HU-059 — Compra para várias pessoas · S · NV

[Índice das HUs](../README.md) · [EP06 — Carrinho, Checkout e Pagamento](README.md)

**Como** comprador, **quero** comprar vários ingressos e identificar cada um com nome e e-mail, **para** que cada pessoa receba e use o próprio ingresso, e eu saiba como está o ingresso de cada uma.

**Pedido do usuário** (20/12/2026). Junta o que já existe ([HU-051](HU-051-dados-dos-participantes.md) dados dos participantes, [HU-056](HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md) envio, [HU-067](../EP07-area-do-participante/HU-067-ingressos-em-meu-nome.md) ingressos em meu nome) num cenário de ponta a ponta, e acrescenta regras de nome e e-mail e a visão do pedido por pessoa.

<!-- app -->
**Na aplicação** (20/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): o cenário do João com 5 pessoas funciona de ponta a ponta, com teste automático. Nome com pelo menos 2 letras; mesmo e-mail com nomes diferentes só avisa; mesmo nome e e-mail em dois ingressos pede `Sim, é a mesma pessoa; pode seguir`. A tela do pedido mostra, por pessoa, o e-mail mascarado, o envio, se já abriu e `Reenviar ingresso` (até 3 vezes por hora). A portaria acha o participante sem acento e mostra o e-mail mascarado. `Corrigir dados` segue a [HU-061](../EP07-area-do-participante/HU-061-editar-dados-do-participante.md).

<a href="../../../imagens/aplicacao/APP-115-pedido-por-pessoa.png"><img src="../../../imagens/aplicacao/APP-115-pedido-por-pessoa.png" alt="Pedido por pessoa: e-mail, envio, abertura e reenviar" width="720"></a>
<a href="../../../imagens/aplicacao/APP-116-mesma-pessoa-duas-vezes.png"><img src="../../../imagens/aplicacao/APP-116-mesma-pessoa-duas-vezes.png" alt="Mesmo nome e e-mail em dois ingressos pede confirmação" width="720"></a>
<!-- /app -->

## Cenário de aceite

João compra 5 ingressos e preenche:

| # | Nome | E-mail digitado | E-mail gravado |
|---|---|---|---|
| 1 | joao | joao@email.com.br | joao@email.com.br (dados da conta, já preenchidos) |
| 2 | maria | maria@email.com.br | maria@email.com.br |
| 3 | mario | mario@email.com.br | mario@email.com.br |
| 4 | luiza | luiza@email.com.br | luiza@email.com.br |
| 5 | Maria João | Maria.Joao@email.com | maria.joao@email.com |

Depois do pagamento:
- Cada um dos 5 recebe um e-mail só com o próprio ingresso (PDF e link). Ninguém recebe o ingresso de outra pessoa.
- João vê os 5 ingressos em Meus ingressos, uma vez cada (o nº 1 é dele e não aparece repetido).
- Maria cria conta com maria@email.com.br e, depois de confirmar o e-mail, vê só o ingresso nº 2, com "Comprado por João" ([HU-067](../EP07-area-do-participante/HU-067-ingressos-em-meu-nome.md)).
- Maria João entra com maria.joao@email.com (ou Maria.Joao@email.com: é o mesmo e-mail) e vê só o nº 5. A Maria não vê o ingresso da Maria João, e vice-versa, apesar dos nomes parecidos.
- Na portaria, a busca por "maria" mostra os ingressos 2 e 5 com nome completo, e-mail mascarado e código curto, para o porteiro escolher o certo ([HU-071](../EP08-check-in-e-credenciamento/HU-071-check-in-manual.md)).
- Este cenário vira um teste automático quando a HU for desenvolvida.

## Regras de nome e e-mail

- **E-mail:** sem espaços nas pontas e gravado em minúsculas (já é assim). `Maria.Joao@email.com` e `maria.joao@email.com` são o mesmo e-mail em todo o sistema: envio, conta, busca e portaria.
- **Nome:** espaços repetidos viram um só (já é assim). Aceita só o primeiro nome, como "joao". O nome é gravado como foi digitado, sem trocar maiúsculas nem acentos; a busca ignora maiúsculas e acentos ("joao" acha "João").
- **Mínimo:** nome com pelo menos 2 letras.
- **E-mail repetido no pedido:** permitido, porque uma criança sem e-mail pode usar o do responsável. A tela avisa, sem bloquear: "Os ingressos 2 e 4 vão para o mesmo e-mail."
- **Nome e e-mail iguais em dois ingressos da mesma sessão:** provável erro de digitação. A tela pede confirmação: "Os ingressos 2 e 4 estão com o mesmo nome e e-mail. É a mesma pessoa duas vezes?" Com o sim, segue.
- **Mesma pessoa em outra sessão ou evento do pedido** (29/12/2026, com `Usar dados de outra sessão` da proposta do carrossel): é o esperado e não pede confirmação. Antes, a regra valia para quaisquer dois ingressos do pedido; com o reaproveitamento, pedir confirmação para a mesma pessoa em sessões diferentes atrapalharia o caso comum.
- **Mesma pessoa em pedidos diferentes:** sem regra nova; limites por pessoa ficam nas regras de venda ([HU-112](../EP12-administracao-do-sistema-e-lgpd/HU-112-regras-de-venda.md)).

## Pedido por pessoa (visão do comprador)

No detalhe do pedido, em Meus ingressos, uma linha por participante:

- Nome, e-mail mascarado (m\*\*\*@email.com.br), tipo (Inteira ou Meia), sessão e situação do ingresso (Disponível, Utilizado, Cancelado, Reembolsado).
- **Envio:** Enviado em dd/mm/aaaa hh:mm, Tentando enviar ou Não foi possível enviar.
- **Aberto:** "Abriu em dd/mm/aaaa hh:mm" quando o participante abre o ingresso pelo link do e-mail ou pela própria conta; "Ainda não abriu" antes disso. Só a primeira abertura é guardada; a abertura pelo comprador não conta.
- **Ações por pessoa:** `Reenviar ingresso` (para o e-mail do participante; até 3 vezes por hora) e `Corrigir dados` ([HU-061](../EP07-area-do-participante/HU-061-editar-dados-do-participante.md), dentro do prazo e do limite). Corrigir o e-mail manda o ingresso para o e-mail novo, e o link antigo deixa de abrir.
- Cancelar ou pedir reembolso de um ingresso só segue a [HU-063](../EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md).
- O participante não vê esta visão: ele vê só o próprio ingresso.
