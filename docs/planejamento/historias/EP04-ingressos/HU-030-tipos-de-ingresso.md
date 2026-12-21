# HU-030 — Tipos de ingresso · M · SY/OD

[Índice das HUs](../README.md) · [EP04 — Ingressos](README.md)

**Como** produtor, **quero** criar os ingressos do evento a partir dos **tipos de entrada** ([HU-171](../EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md): inteira, meia…), com preço, quantidade, mín./máx. por pedido e período de venda, **para** oferecer as opções certas.

> MVP (03/12/2026): cada sessão tem **1 ingresso do espetáculo**, sem setor e sem lugar marcado (o público senta em qualquer lugar), vendido como **Inteira** ou **Meia-entrada** (ex.: R$ 80,00 e R$ 40,00). Todos os tipos consomem a capacidade da sessão.

<!-- telas -->
**Tela no protótipo:** T04-lista Ingressos do evento (lista)

<a href="../../../imagens/prototipo/T04-lista.png"><img src="../../../imagens/prototipo/T04-lista.png" alt="T04-lista · Ingressos do evento (lista)" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Etapa 3 Ingresso: lista com criar, editar, duplicar, excluir (sem vendas) e reordenar; quantidade por sessão limitada à capacidade; período de vendas; visível ou oculto; resumo por sessão. Em 18/12/2026 (lote 3): o ingresso salvo vem primeiro, com `Editar` à vista e `Duplicar`/`Excluir` em `Mais ações`; o resumo por sessão separa capacidade da sessão, limite de venda e limite de meia-entrada. Os status Em breve, Vendas encerradas e Esgotado dependem da página do evento, ainda não pronta.

<a href="../../../imagens/aplicacao/APP-08-ingresso-modelo.png"><img src="../../../imagens/aplicacao/APP-08-ingresso-modelo.png" alt="Etapa Ingresso com o modelo Inteira + Meia" width="720"></a>
<a href="../../../imagens/aplicacao/APP-09-ingresso-erros.png"><img src="../../../imagens/aplicacao/APP-09-ingresso-erros.png" alt="Etapa Ingresso com erros" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Ingresso pode ser pago ou gratuito.
- No assistente (T04) há uma **lista de ingressos** e o botão `+ Novo ingresso`, que abre o formulário em linha: nome\*, descrição curta, **preço da inteira\***, meia-entrada ([HU-032](HU-032-meia-entrada.md)), **quantidade por sessão\*** (não passa da capacidade da sessão), limite por pedido (padrão 6), período de vendas (segue a abertura da venda de ingressos, [HU-181](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md), ou datas próprias), e visível/oculto. Não há lotes (HU-031 removida, 04/12/2026).
- Cada ingresso da lista pode ser editado, duplicado ou excluído (só enquanto não houver vendas). Um resumo por sessão mostra capacidade, ingressos à venda e meias.
- Fora do período de venda, o ingresso aparece como "Em breve" ou "Vendas encerradas".
- Ao esgotar, exibe "Esgotado".
- **Crianças até 2 anos não pagam** (usuário, 09/12/2026): entram no colo do responsável, sem ingresso, e não contam na capacidade da sessão (confirmado pelo usuário em 09/12/2026). A página do evento, a etapa Ingressos da compra e a política do evento ([HU-019](../EP02-gestao-de-eventos/HU-019-politica-do-evento.md)) mostram a regra.
