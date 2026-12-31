# HU-045 — Adicionar ao calendário · S · OD

[Índice das HUs](../README.md) · [EP05 — Vitrine e Descoberta](README.md)

**Como** comprador, **quero** adicionar o evento ao Google Calendar/Outlook (.ics), **para** não esquecer.

**Pedido do usuário** (19/12/2026): o e-mail dos ingressos traz a agenda. Prioridade passou de C para S.

<!-- app -->
**Na aplicação** (20/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): o e-mail do ingresso leva o `agenda.ics` anexo e os links do Google Agenda e do Outlook; a tela do ingresso, Meus ingressos (por sessão) e a página do evento (por sessão) mostram `Google Agenda`, `Outlook` e `Arquivo .ics`. Convite com nome, início e fim (sessão sem término: 2 horas), local com endereço, abertura dos portões e o link do ingresso (só no do e-mail); alarmes 1 dia e 2 horas antes; sem QR Code, CPF ou valor. O aviso de adiamento leva o .ics com a nova data e o de cancelamento, o .ics que apaga o compromisso, com o mesmo identificador.

<a href="../../../imagens/aplicacao/APP-18-pagina-do-evento.png"><img src="../../../imagens/aplicacao/APP-18-pagina-do-evento.png" alt="Página do evento com Adicionar à agenda por sessão" width="720"></a>
<a href="../../../imagens/aplicacao/APP-120-ingresso-agenda-e-carteira.png"><img src="../../../imagens/aplicacao/APP-120-ingresso-agenda-e-carteira.png" alt="Ingresso com a Carteira do Google e a agenda" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- **No e-mail do ingresso** ([HU-056](../EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)): anexo `.ics` da sessão do participante e os botões `Google Agenda` e `Outlook`. Os mesmos botões aparecem na tela Ingresso para entrada, em Meus ingressos e na página do evento (esta, por sessão).
- **Conteúdo:** nome do evento, início e fim da sessão no fuso do evento, local com endereço completo e, na descrição, o link para abrir o ingresso. Sessão sem horário de término usa a duração informada no evento.
- **Lembrete:** alarme 1 dia antes e 2 horas antes, que a pessoa pode apagar na própria agenda.
- **Sem dados do pedido:** o convite não leva QR Code, CPF nem valor; o ingresso continua sendo o QR do e-mail, do PDF ou da Carteira ([HU-064](../EP07-area-do-participante/HU-064-ingresso-na-carteira-digital.md)).
- **Adiamento e cancelamento** ([HU-017](../EP02-gestao-de-eventos/HU-017-adiar-evento.md), [HU-018](../EP02-gestao-de-eventos/HU-018-cancelar-evento.md)): o e-mail que avisa leva o `.ics` atualizado, com o mesmo identificador, para a agenda trocar a data ou apagar o compromisso.
- Um `.ics` por sessão: quem tem ingressos de duas sessões recebe um convite para cada.

