# HU-013 — Modelos de evento · S · OD

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** criar eventos a partir de um modelo (tipos de ingresso, perguntas, comunicações e políticas pré-configurados), **para** agilizar eventos recorrentes.

<!-- app -->
**Na aplicação** (21/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Mais ações › Salvar como modelo` guarda uma fotografia das configurações do evento (as mesmas da duplicação, com as imagens copiadas). `Meus eventos › Criar a partir de modelo` lista os modelos com o que cada um traz; `Criar evento` pede o nome e abre o assistente no rascunho novo. Mudar o evento de origem não muda o modelo, e excluir o modelo não muda os eventos criados com ele.

<a href="../../../imagens/aplicacao/APP-130-modelos-de-evento.png"><img src="../../../imagens/aplicacao/APP-130-modelos-de-evento.png" alt="Modelos de evento" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Salvar como modelo a partir de um evento, com nome único; o modelo guarda ingressos, locais e capacidade, e-mails automáticos, política própria e imagens daquele momento.
- Criar evento a partir do modelo: nasce em rascunho, sem sessões e datas, e segue o assistente.
- Excluir modelo não altera os eventos já criados.
- Perguntas de inscrição entram no modelo quando a [HU-016](HU-016-perguntas-de-inscricao.md) existir.
