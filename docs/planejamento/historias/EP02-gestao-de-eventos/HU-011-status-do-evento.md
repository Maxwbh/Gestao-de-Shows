# HU-011 — Status do evento · M · OD

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** ver o status de cada evento (Rascunho → Publicado → Vendas encerradas → Realizado → Cancelado) na lista de eventos, **para** ter visão da operação.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Meus eventos tem a coluna e o filtro de status. No painel do evento, `Mais ações › Status e histórico` mostra o status, os botões das mudanças permitidas (Encerrar vendas, Reabrir vendas, Marcar como realizado, com confirmação) e o histórico com quem e quando. Transição fora da ordem é recusada e tudo vai para a auditoria. O beat marca como Realizado 12 horas depois da última sessão.

<a href="../../../imagens/aplicacao/APP-86-status-do-evento.png"><img src="../../../imagens/aplicacao/APP-86-status-do-evento.png" alt="Status e histórico do evento" width="720"></a>
<!-- /app -->

<!-- telas -->
**Tela no protótipo:** T01 Meus eventos

<a href="../../../imagens/prototipo/T01.png"><img src="../../../imagens/prototipo/T01.png" alt="T01 · Meus eventos" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): T01 Meus eventos

<a href="../../../imagens/prototipo-administracao/T01.png"><img src="../../../imagens/prototipo-administracao/T01.png" alt="T01 · Meus eventos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- **Status simples no MVP** (usuário, 09/12/2026): a lista de eventos mostra a coluna Status e filtra por status. O quadro por estágios (kanban) fica para a Release 2; no Odoo os estágios são livres e editáveis.
- Transições permitidas são validadas (ex.: não volta de "Realizado" para "Rascunho").
- Mudança de estágio é registrada no histórico com usuário e data/hora.
