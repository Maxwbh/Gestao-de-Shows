# HU-072 — Consulta offline na portaria · S · SY/NV

[Índice das HUs](../README.md) · [EP08 — Check-in e Credenciamento](README.md)

> **Versão futura, sem previsão de lançamento** (decisão de 21/12/2026): não é essencial para o funcionamento do sistema. Veja o [roadmap](../../roadmap.md#versão-futura-sem-previsão-de-lançamento).

**Como** operador, **quero** consultar a lista de ingressos sem internet, **para** orientar o público enquanto a conexão volta.

**Critérios de aceite**
- Download prévio da lista de ingressos do evento.
- **Só consulta** (usuário, 09/12/2026): sem conexão, o leitor mostra se o ingresso existe, a sessão e o tipo, mas **não confirma a entrada**. A regra "ingresso + leitor" ([HU-070](HU-070-check-in-por-qr-code.md)) só é garantida online; registrar entrada offline permitiria 2 entradas com o mesmo ingresso.
- A tela avisa "Sem conexão · só consulta, entrada não registrada". Quando a conexão volta, o operador lê o ingresso de novo.
- No MVP o check-in é online: a falha de conexão é tratada na [HU-070](HU-070-check-in-por-qr-code.md) ("Sem conexão · entrada não confirmada" e consulta do resultado antes de repetir).
