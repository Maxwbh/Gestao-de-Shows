# HU-167 — Painel de kits · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** administrador, **quero** acompanhar os kits vendidos e o uso dos cupons, **para** controlar o valor pago, os descontos e os descontos pendentes.

<!-- telas -->
**Tela no protótipo:** K01 Kits do evento · E01 Painel do evento: visão geral

<a href="../../../imagens/prototipo/K01.png"><img src="../../../imagens/prototipo/K01.png" alt="K01 · Kits do evento" width="720"></a>

<a href="../../../imagens/prototipo/K01-filtro.png"><img src="../../../imagens/prototipo/K01-filtro.png" alt="K01 · Filtro por evento e "Desconto pendente"" width="720"></a>

<a href="../../../imagens/prototipo/K01-salvo.png"><img src="../../../imagens/prototipo/K01-salvo.png" alt="K01 · Kit salvo com venda fechada" width="720"></a>

<a href="../../../imagens/prototipo/E01.png"><img src="../../../imagens/prototipo/E01.png" alt="E01 · Painel do evento: visão geral" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): E01 Painel do evento · K01 Kits do evento

<a href="../../../imagens/prototipo-administracao/E01.png"><img src="../../../imagens/prototipo-administracao/E01.png" alt="E01 · Painel do evento (administracao.html)" width="720"></a>

<a href="../../../imagens/prototipo-administracao/K01.png"><img src="../../../imagens/prototipo-administracao/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): aba `Kits` do painel: totais (kits vendidos com os sem cobrança, valor pago, usos de cupom, descontos pendentes), filtros Todas, À venda, Venda fechada e Desconto pendente com contagem, e um cartão por kit com a composição, preço, vendidos, valor pago, desconto máximo, usos por cupom do item, selo da venda com o motivo (pausado, venda de kits fechada, período, esgotado) e `Definir desconto`. Em 18/12/2026 (lote 3): cada kit mostra em linha Situação (com o motivo), Preço, Vendidos e Pendência; `Resolver pendência` fica junto do aviso "Cupom N com desconto a definir"; composição recolhida e ações secundárias em `Mais ações`. Ao abrir o kit, a lista de vendas mostra pedido, titular, data, situação (Pago, Sem cobrança, Aguardando pagamento) e os cupons com os usos. A busca de cupom existe desde 19/12/2026 (`Buscar cupom de kit`, [HU-183](HU-183-regerar-cupom-de-kit-vazado.md)); desde 30/12/2026, as vendas do kit têm o filtro por titular (nome ou e-mail), `Baixar CSV` (pedido, titular, data, situação e cada cupom com desconto e usos, com o filtro aplicado) e `Reenviar e-mail` dos cupons em cada pedido pago ou sem cobrança (chave nova, registrada no log de e-mails).

<a href="../../../imagens/aplicacao/APP-54-kits-do-evento.png"><img src="../../../imagens/aplicacao/APP-54-kits-do-evento.png" alt="Kits do evento na aplicação" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Por kit: vendidos, valor pago, cupons gerados e usos (gerados, gastos, restantes, com desconto a definir e expirados), e desconto total concedido. Kit com mais de um item mostra o uso por item (ex.: Kit Expressar: usos do cupom de 100% e do cupom de X%).
- Filtro por titular e exportação CSV. **Buscar cupom** pelo código leva à ficha do cupom ([HU-183](HU-183-regerar-cupom-de-kit-vazado.md)).
- **Vendas do kit** (revisão do administrador dos kits, 04/12/2026): ao abrir um kit, a lista de pedidos mostra pedido, titular, data, situação (Aguardando pagamento, Pago, Sem cobrança, Estornado) e os usos dos cupons. Ações: reenviar o e-mail dos cupons ([HU-175](../EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md)), abrir a ficha do cupom ([HU-183](HU-183-regerar-cupom-de-kit-vazado.md)) e reembolsar o kit, só sem nenhum uso ([HU-082](../EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)).
- Kits emitidos sem cobrança ([HU-035](../EP04-ingressos/HU-035-cortesias.md)) contam como vendidos e aparecem indicados à parte ("121 vendidos · 3 sem cobrança"), com R$ 0,00 no valor pago.
- Filtros por evento e por situação (Todas, À venda, Venda fechada, Desconto pendente), com contagem; os filtros se mantêm ao abrir e fechar o cadastro. Cada linha mostra o selo da venda ("À venda" ou "Venda fechada"), o selo "Desconto pendente" quando houver (os dois podem aparecer juntos, usuário 04/12/2026), e o botão "Abrir venda"/"Fechar venda". Os totais acompanham o filtro.
- Destaque para kits com **desconto a definir** ([HU-162](HU-162-desconto-a-definir.md)), com quantos cupons aguardam e o aviso de que a venda de ingressos não abre enquanto houver pendência (ex.: Kit Expressar com X a definir).
