# HU-100 — Painel do evento (vendas em tempo real) · M · SY

[Índice das HUs](../README.md) · [EP11 — Relatórios e Painéis](README.md)

**Como** produtor, **quero** um painel por evento, **para** acompanhar vendas e ocupação e chegar rápido às ações do evento.

<!-- telas -->
**Tela no protótipo:** E01 Painel do evento: visão geral

<a href="../../../imagens/prototipo/E01.png"><img src="../../../imagens/prototipo/E01.png" alt="E01 · Painel do evento: visão geral" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): E01 Painel do evento · R01 Relatórios e exportações

<a href="../../../imagens/prototipo-administracao/E01.png"><img src="../../../imagens/prototipo-administracao/E01.png" alt="E01 · Painel do evento (administracao.html)" width="720"></a>

<a href="../../../imagens/prototipo-administracao/R01.png"><img src="../../../imagens/prototipo-administracao/R01.png" alt="R01 · Relatórios e exportações (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (16/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): em Meus eventos, o evento publicado abre o `Painel do evento`. O topo filtra por sessão (vendidos/capacidade em cada uma ou Todas). Os cartões Página do evento, Venda de kits e Venda de ingressos mostram a situação e abrem ou fecham cada venda na hora, com os requisitos e a auditoria. Indicadores: ingressos vendidos / capacidade (+ hoje), valor pago (ingressos + kits pagos − reembolsos concluídos), aguardando pagamento, cupons de cortesia usados e check-ins (hoje); os usos restantes dos cupons de kit aparecem só como informação. Vendas por dia dos últimos 14 dias, ocupação por sessão e vendas por ingresso. A tela se atualiza a cada minuto. Atalhos: editar evento, vendas e checklist, novo cupom e ver página. Abas Visão geral, [Participantes](HU-101-lista-de-participantes.md) [Cortesias](../EP04-ingressos/HU-035-cortesias.md) e [Portaria](../EP15-cadastros-da-administracao/HU-176-equipe-da-portaria-por-evento.md); kits e adiar/cancelar entram com as suas telas. Em 17/12/2026 (revisão de UX, lote 1): cabeçalho próprio do painel, sem Meus ingressos e Carrinho; topo do evento fixo com nome, status, seletor de sessão e as abas Visão geral, Sessões e ingressos, Kits e cupons, Participantes e Portaria; a Visão geral abre com a faixa vendidos, disponíveis, aguardando pagamento e valor pago; abrir e fechar vendas foi para Sessões e ingressos, com confirmação que descreve o efeito.

<a href="../../../imagens/aplicacao/APP-43-painel-do-evento.png"><img src="../../../imagens/aplicacao/APP-43-painel-do-evento.png" alt="Painel do evento na aplicação" width="720"></a>
<a href="../../../imagens/aplicacao/APP-66-sessoes-e-ingressos.png"><img src="../../../imagens/aplicacao/APP-66-sessoes-e-ingressos.png" alt="Aba Sessões e ingressos" width="720"></a>
<a href="../../../imagens/aplicacao/APP-67-confirmar-fechar-venda.png"><img src="../../../imagens/aplicacao/APP-67-confirmar-fechar-venda.png" alt="Confirmação de fechar a venda de ingressos" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Indicadores: ingressos vendidos / capacidade, valor pago (pagos − reembolsos), pedidos aguardando pagamento, cortesias, check-ins (no dia do evento).
- Vendas por dia (gráfico) e ocupação por sessão (vendidos e disponíveis da capacidade). Os cupons de kit não usados aparecem só como informação.
- Atalhos: editar evento, cupons, kits, participantes, cortesias, adiar/cancelar, portaria.
- Atualiza sozinho a cada minuto.
