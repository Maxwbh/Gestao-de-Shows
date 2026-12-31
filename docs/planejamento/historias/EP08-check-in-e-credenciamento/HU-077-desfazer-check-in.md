# HU-077 — Desfazer check-in · S · NV

[Índice das HUs](../README.md) · [EP08 — Check-in e Credenciamento](README.md)

**Como** operador com permissão, **quero** desfazer um check-in feito por engano, **para** corrigir o registro (com auditoria).

<!-- app -->
**Na aplicação** (21/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Desfazer entrada` na aba Equipe e entradas, nas Ocorrências de "Já utilizado" e na busca por código, nome ou nº do pedido (só Administrador e Produtor). A tela mostra participante, ingresso, sessão, hora, operador e origem e exige o motivo; a entrada sai da presença, o ingresso volta a Disponível e a próxima leitura o valida de novo. O registro original fica em "Entradas desfeitas" e na auditoria.

<a href="../../../imagens/aplicacao/APP-126-desfazer-entrada.png"><img src="../../../imagens/aplicacao/APP-126-desfazer-entrada.png" alt="Desfazer entrada com motivo" width="720"></a>
<!-- /app -->

<!-- telas -->
**Tela no protótipo:** P07 Portaria

<a href="../../../imagens/prototipo/P07.png"><img src="../../../imagens/prototipo/P07.png" alt="P07 · Ocorrências, desfazer fora do MVP" width="720"></a>

<!-- /telas -->

> Fica fora do MVP (usuário, 04/12/2026); entregue antes, em 21/12/2026.

**Critérios de aceite**
- Só o responsável pela portaria (Administrador ou Produtor do evento) desfaz uma entrada, a partir de Ocorrências ou da busca (revisão da portaria, 04/12/2026).
- A tela mostra a entrada original (participante, sessão, hora, operador, origem) e exige o motivo.
- A reversão é registrada na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)) sem apagar o histórico; a contagem ([HU-075](HU-075-painel-de-entrada-em-tempo-real.md)) é atualizada.
- Antes de uma nova entrada, o ingresso é validado de novo (sessão, situação, cancelamento).
