# HU-143 — Checklist de publicação · M · NV

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** ver uma lista do que falta para publicar, **para** resolver tudo de uma vez.

<!-- telas -->
**Tela no protótipo:** T05 Assistente ⓸ Revisar e publicar

<a href="../../../imagens/prototipo/T05.png"><img src="../../../imagens/prototipo/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<a href="../../../imagens/prototipo/T05-sem-ingresso.png"><img src="../../../imagens/prototipo/T05-sem-ingresso.png" alt="T05 · Checklist sem ingresso cadastrado (publica e vende kits)" width="720"></a>

<a href="../../../imagens/prototipo/T05-pendente.png"><img src="../../../imagens/prototipo/T05-pendente.png" alt="T05 · Checklist com pendências e botão de correção direta" width="720"></a>

<a href="../../../imagens/prototipo/T02-corrigir.png"><img src="../../../imagens/prototipo/T02-corrigir.png" alt="T02 · Corrigindo a partir da revisão (erro no campo e "Voltar à revisão")" width="720"></a>

<a href="../../../imagens/prototipo/T05-idealizado.png"><img src="../../../imagens/prototipo/T05-idealizado.png" alt="T05 · Checklist do evento só idealizado: publica só com o nome" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): "O que falta" por ação na etapa 4 (10/12/2026): Para publicar a página, Para abrir a venda de kits (opcional) e Para abrir a venda de ingressos; só o primeiro desativa o botão, com o motivo. Ingresso gratuito não pede conta de recebimento. Cada pendência diz o que falta e tem `Corrigir em …`, que abre a etapa com o campo marcado e a faixa "Corrigindo a partir da revisão"; `Salvar e voltar à revisão` volta direto ao ⓸. Recomendados: descrição com mais de 200 caracteres e texto alternativo nas imagens. A política de cancelamento ainda não entra ([HU-019](HU-019-politica-do-evento.md)). Em 11/12/2026: sem sessão, para publicar basta o nome; data, local e capacidade e ao menos 1 imagem passam a **Para abrir a venda de ingressos**, com `Informar em Data e local`; evento já no ar sem imagem continua no ar.

<a href="../../../imagens/aplicacao/APP-12-revisar.png"><img src="../../../imagens/aplicacao/APP-12-revisar.png" alt="Checklist na revisão" width="720"></a>
<a href="../../../imagens/aplicacao/APP-16-corrigir-pela-revisao.png"><img src="../../../imagens/aplicacao/APP-16-corrigir-pela-revisao.png" alt="Correção aberta pelo checklist" width="720"></a>
<a href="../../../imagens/aplicacao/APP-35-revisar-sem-data-e-local.png"><img src="../../../imagens/aplicacao/APP-35-revisar-sem-data-e-local.png" alt="Revisão de evento sem data e local" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Pendências **por ação**, com link direto para corrigir (usuário, 04/12/2026; separadas por venda na revisão de UX, 10/12/2026), para não dar a impressão de que todo evento precisa de kit ou de conta:
  - **Para publicar a página** (bloqueiam a publicação): nome na fase de kits sem sessão. Com sessões cadastradas, exigir nome, categoria, ao menos uma imagem e sessões válidas. Data, local e capacidade não bloqueiam (usuário, 10/12/2026). Evento já publicado só com o nome que depois recebe as sessões **continua no ar** mesmo sem imagem; a falta de imagem passa a impedir só a abertura da venda de ingressos (usuário, 10/12/2026).
  - **Para abrir a venda de kits** (opcional; não bloqueia a publicação): ao menos 1 kit e conta de recebimento configurada e testada. Sem kit, só a venda de kits fica fechada.
  - **Para abrir a venda de ingressos** (não bloqueia a publicação): local e ao menos 1 sessão com data e capacidade do evento no local ("Data e local: a definir", com `Corrigir em Data e local`); ao menos 1 imagem, quando o evento já está publicado sem ela (`Corrigir em Básico`); ao menos 1 ingresso; conta de recebimento só se houver ingresso pago (ingresso gratuito não precisa); nenhum kit com desconto a definir, se houver kit ([HU-012](HU-012-publicar-evento.md), [HU-162](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md), [HU-181](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)).
- O checklist é calculado com os dados preenchidos e o servidor revalida tudo ao publicar e ao abrir cada venda.
- Itens recomendados (ex.: "Adicione uma descrição com mais de 200 caracteres", "Configure a política de cancelamento") não bloqueiam a publicação.
- O botão "Publicar" fica desabilitado enquanto houver item que bloqueia a publicação, com o motivo exibido.
- Cada pendência diz o que falta em texto (ex.: "Nome do evento: falta preencher", "Capacidade do evento no UNIFEMM acima da capacidade do local") e tem um botão de correção ("Corrigir em Básico", "Corrigir em Data e local"). O botão abre a etapa com o campo marcado em vermelho e a mensagem de erro, e mostra a faixa "Corrigindo a partir da revisão" com o botão `Voltar à revisão`, que volta direto ao ⓸ sem passar pelas etapas do meio (matriz de UX, 04/12/2026).
