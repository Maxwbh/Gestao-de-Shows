# HU-143 — Checklist de publicação · M · NV

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** ver uma lista do que falta para publicar, **para** resolver tudo de uma vez.

<!-- telas -->
**Tela no protótipo:** T05 Assistente ⓸ Revisar e publicar

<a href="../../../assets/telas/T05.png"><img src="../../../assets/telas/T05.png" alt="T05 · Assistente ⓸ Revisar e publicar" width="720"></a>

<a href="../../../assets/telas/T05-sem-ingresso.png"><img src="../../../assets/telas/T05-sem-ingresso.png" alt="T05 · Checklist sem ingresso cadastrado (publica e vende kits)" width="720"></a>

<a href="../../../assets/telas/T05-pendente.png"><img src="../../../assets/telas/T05-pendente.png" alt="T05 · Checklist com pendências e botão de correção direta" width="720"></a>

<a href="../../../assets/telas/T02-corrigir.png"><img src="../../../assets/telas/T02-corrigir.png" alt="T02 · Corrigindo a partir da revisão (erro no campo e "Voltar à revisão")" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Checklist em dois grupos na etapa 4; só "Para publicar" desativa o botão, com o motivo. Cada pendência diz o que falta e tem `Corrigir em …`, que abre a etapa com o campo marcado e a faixa "Corrigindo a partir da revisão"; `Salvar e voltar à revisão` volta direto ao ⓸. Recomendados: descrição com mais de 200 caracteres e texto alternativo nas imagens. A política de cancelamento ainda não entra ([HU-019](HU-019-politica-do-evento.md)).

<a href="../../../assets/app/APP-12-revisar.png"><img src="../../../assets/app/APP-12-revisar.png" alt="Checklist na revisão" width="720"></a>
<a href="../../../assets/app/APP-16-corrigir-pela-revisao.png"><img src="../../../assets/app/APP-16-corrigir-pela-revisao.png" alt="Correção aberta pelo checklist" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Itens obrigatórios em dois grupos, com link direto para corrigir (usuário, 04/12/2026):
  - **Para publicar** (bloqueiam a publicação): nome e categoria, ao menos 1 imagem, sessões e local.
  - **Para abrir as vendas** (não bloqueiam a publicação): conta de recebimento configurada e testada, ao menos 1 kit, ao menos 1 ingresso e nenhum kit com desconto a definir. Sem kit, a venda de kits fica fechada; sem ingresso ou com desconto a definir, a venda de ingressos fica fechada ([HU-012](HU-012-publicar-evento.md), [HU-162](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md), [HU-181](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)).
- O checklist é calculado com os dados preenchidos e o servidor revalida tudo ao publicar e ao abrir cada venda.
- Itens recomendados (ex.: "Adicione uma descrição com mais de 200 caracteres", "Configure a política de cancelamento") não bloqueiam a publicação.
- O botão "Publicar" fica desabilitado enquanto houver item que bloqueia a publicação, com o motivo exibido.
- Cada pendência diz o que falta em texto (ex.: "Nome do evento: falta preencher", "Capacidade do evento no UNIFEMM acima da capacidade do local") e tem um botão de correção ("Corrigir em Básico", "Corrigir em Data e local"). O botão abre a etapa com o campo marcado em vermelho e a mensagem de erro, e mostra a faixa "Corrigindo a partir da revisão" com o botão `Voltar à revisão`, que volta direto ao ⓸ sem passar pelas etapas do meio (matriz de UX, 04/12/2026).
