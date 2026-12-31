# HU-091 — Comunicações automáticas agendadas · M · OD

[Índice das HUs](../README.md) · [EP10 — Marketing e Comunicação](README.md)

**Como** produtor, **quero** configurar e-mails automáticos (após compra, X dias antes, X horas antes, após o evento), **para** engajar os participantes sem esforço manual.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Mais ações › E-mails automáticos` no painel do evento: após a compra, X dias ou X horas antes da sessão e X horas depois do fim, com o lembrete do sistema ou um modelo personalizado. O beat envia a cada 15 minutos, um e-mail por ingresso, sem repetir (de novo só se o evento for adiado); falhas são tentadas de novo. Log de envio por participante.

<a href="../../../imagens/aplicacao/APP-103-emails-automaticos.png"><img src="../../../imagens/aplicacao/APP-103-emails-automaticos.png" alt="E-mails automáticos do evento" width="720"></a>
<a href="../../../imagens/aplicacao/APP-102-log-de-envios.png"><img src="../../../imagens/aplicacao/APP-102-log-de-envios.png" alt="Log de envios" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Modelos editáveis com variáveis (nome, evento, data, local, link do ingresso).
- Log de envio por participante.
