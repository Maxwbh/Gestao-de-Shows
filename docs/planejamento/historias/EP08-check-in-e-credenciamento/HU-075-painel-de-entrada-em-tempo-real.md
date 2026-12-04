# HU-075 — Painel de entrada em tempo real · M (contagem básica) · SY

[Índice das HUs](../README.md) · [EP08 — Check-in e Credenciamento](README.md)

**Como** produtor, **quero** ver quantos participantes já entraram e quantos faltam, por sessão e portão, **para** gerenciar a lotação.

<!-- telas -->
**Tela no protótipo:** P05 Portaria

<a href="../../../assets/telas/P05.png"><img src="../../../assets/telas/P05.png" alt="P05 · Visão geral: contagem por sessão" width="720"></a>

<!-- /telas -->

> A contagem básica por sessão entrou no MVP (usuário, 04/12/2026). Portões, gráfico por horário e painel completo ficam para a Release 2.

**Critérios de aceite**
- Em **Visão geral** do responsável pela portaria, por sessão: ingressos válidos (emitidos e aptos), **presentes** e **ainda não entraram**, com "Atualizado às HH:MM:SS" (revisão da portaria, 04/12/2026).
- Recusas (outra sessão, já utilizado, cancelado, inválido, meia recusada) são contadas à parte e não somam na presença.
- Entradas do modo de teste ([HU-176](../EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md)) não aparecem na contagem.
- Release 2: por portão e por horário de pico.
