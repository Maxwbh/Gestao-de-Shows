# HU-011 — Status do evento · M · OD

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** ver o status de cada evento (Rascunho → Publicado → Vendas encerradas → Realizado → Cancelado) na lista de eventos, **para** ter visão da operação.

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
