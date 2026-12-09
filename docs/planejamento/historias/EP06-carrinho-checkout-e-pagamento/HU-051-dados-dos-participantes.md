# HU-051 — Dados dos participantes · M · SY/OD

[Índice das HUs](../README.md) · [EP06 — Carrinho, Checkout e Pagamento](README.md)

**Como** comprador, **quero** informar os dados de cada participante , **para** emitir ingressos nominais.

<!-- telas -->
**Tela no protótipo:** K06 Compra de ingressos

<a href="../../../assets/telas/K06-participantes.png"><img src="../../../assets/telas/K06-participantes.png" alt="K06 · Etapa 2: nome e e-mail de cada ingresso" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- O comprador está logado ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)). Opção "usar meus dados" para o primeiro ingresso, com os dados da conta.
- Para cada ingresso, pedir **nome e e-mail** do participante. O CPF não é pedido: o ingresso fica vinculado ao CPF do comprador ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)) (usuário, 04/12/2026).
- Validação do e-mail por participante; cada participante recebe o próprio ingresso ([HU-056](HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)).
- Perguntas de inscrição ficam para a Release 2 ([HU-016](../EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md)) (revisão do comprador, 09/12/2026).
