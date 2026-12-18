# HU-077 — Desfazer check-in · S · NV

[Índice das HUs](../README.md) · [EP08 — Check-in e Credenciamento](README.md)

**Como** operador com permissão, **quero** desfazer um check-in feito por engano, **para** corrigir o registro (com auditoria).

<!-- telas -->
**Tela no protótipo:** P07 Portaria

<a href="../../../imagens/prototipo/P07.png"><img src="../../../imagens/prototipo/P07.png" alt="P07 · Ocorrências, desfazer fora do MVP" width="720"></a>

<!-- /telas -->

> Fica fora do MVP (usuário, 04/12/2026); os critérios abaixo orientam a Release 2.

**Critérios de aceite**
- Só o responsável pela portaria (Administrador ou Produtor do evento) desfaz uma entrada, a partir de Ocorrências ou da busca (revisão da portaria, 04/12/2026).
- A tela mostra a entrada original (participante, sessão, hora, operador, origem) e exige o motivo.
- A reversão é registrada na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)) sem apagar o histórico; a contagem ([HU-075](HU-075-painel-de-entrada-em-tempo-real.md)) é atualizada.
- Antes de uma nova entrada, o ingresso é validado de novo (sessão, situação, cancelamento).
