# HU-061 — Editar dados do participante · S · SY

[Índice das HUs](../README.md) · [EP07 — Área do Participante](README.md)

**Como** comprador, **quero** corrigir o nome e o e-mail do participante uma vez até 24h antes do evento, **para** corrigir erros de digitação.

**Release 2** (usuário, 09/12/2026). Fica separada da transferência ([HU-062](HU-062-transferir-ingresso.md), Release 3).

<!-- app -->
**Na aplicação** (20/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Corrigir dados` em cada pessoa da tela do pedido ([HU-059](../EP06-carrinho-checkout-e-pagamento/HU-059-compra-para-varias-pessoas.md)), só em ingresso disponível. Limite (padrão 1 correção por ingresso; 0 desliga) e prazo (padrão até 24 horas antes da sessão) em Configurações › Regras de venda. Nome com pelo menos 2 letras e e-mail válido; sem mudança não grava. O ingresso, o código e o QR Code não mudam; o ingresso corrigido vai por e-mail e, com e-mail novo, o link enviado antes deixa de abrir e o ingresso passa para a conta do e-mail novo ([HU-067](HU-067-ingressos-em-meu-nome.md)). O histórico fica no pedido: quando, nome antes e depois e e-mails mascarados.

<a href="../../../imagens/aplicacao/APP-117-corrigir-participante.png"><img src="../../../imagens/aplicacao/APP-117-corrigir-participante.png" alt="Corrigir dados do participante" width="720"></a>
<a href="../../../imagens/aplicacao/APP-118-participante-corrigido.png"><img src="../../../imagens/aplicacao/APP-118-participante-corrigido.png" alt="Pedido com a correção no histórico" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Só corrige os dados da **mesma pessoa**; trocar o participante por outra pessoa é transferência ([HU-062](HU-062-transferir-ingresso.md)), fora do MVP.
- O QR Code **não muda**: o ingresso continua o mesmo, com nome e e-mail corrigidos.
- Limite de edições e prazo configuráveis pelo produtor.
- A correção fica registrada no histórico do pedido (quem, quando, valor anterior).
