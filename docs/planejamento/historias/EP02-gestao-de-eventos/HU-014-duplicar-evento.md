# HU-014 — Duplicar evento · S · SY

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** duplicar um evento existente, **para** criar uma nova edição sem redigitar tudo.

<!-- app -->
**Na aplicação** (21/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Mais ações › Duplicar evento` no painel do evento pede o nome da nova edição e mostra o que vai junto. A nova edição nasce em rascunho com descrição, classificação, visibilidade, locais e capacidade, imagens (cópia física), ingressos com meia e limites, e-mails automáticos e política própria; sessões e datas ficam em branco e o assistente abre na etapa Data e local. Vendas, participantes, cupons, cortesias, kits e portaria não vão. A duplicação vai para a auditoria.

<a href="../../../imagens/aplicacao/APP-129-duplicar-evento.png"><img src="../../../imagens/aplicacao/APP-129-duplicar-evento.png" alt="Duplicar evento com o que vai junto" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Copia configurações, ingressos (sem vendas), perguntas e comunicações; datas ficam em branco.
