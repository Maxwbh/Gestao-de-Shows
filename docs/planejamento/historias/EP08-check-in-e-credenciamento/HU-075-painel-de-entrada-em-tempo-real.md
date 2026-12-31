# HU-075 — Painel de entrada em tempo real · M (contagem básica) · SY

[Índice das HUs](../README.md) · [EP08 — Check-in e Credenciamento](README.md)

**Como** produtor, **quero** ver quantos participantes já entraram e quantos faltam, por sessão e portão, **para** gerenciar a lotação.

<!-- telas -->
**Tela no protótipo:** P05 Portaria

<a href="../../../imagens/prototipo/P05.png"><img src="../../../imagens/prototipo/P05.png" alt="P05 · Visão geral: contagem por sessão" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): na aba `Portaria` do painel, por sessão: válidos (ingressos emitidos e aptos), presentes, ainda não entraram e recusas à parte (falhas de conexão não contam como recusa), com "Atualizado às hh:mm". As entradas vêm da tela de check-in, ainda a fazer.

<a href="../../../imagens/aplicacao/APP-46-portaria.png"><img src="../../../imagens/aplicacao/APP-46-portaria.png" alt="Portaria na aplicação" width="720"></a>
<!-- /app -->

> A contagem básica por sessão entrou no MVP (usuário, 04/12/2026). Portões, gráfico por horário e painel completo ficam para a Release 2.

**Critérios de aceite**
- Em **Visão geral** do responsável pela portaria, por sessão: ingressos válidos (emitidos e aptos), **presentes** e **ainda não entraram**, com "Atualizado às hh:mm" (revisão da portaria, 04/12/2026).
- Recusas (outra sessão, já utilizado, cancelado, inválido, meia recusada) são contadas à parte e não somam na presença.
- Entradas do modo de teste ([HU-176](../EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md)) não aparecem na contagem.
- Release 2: por portão e por horário de pico.
