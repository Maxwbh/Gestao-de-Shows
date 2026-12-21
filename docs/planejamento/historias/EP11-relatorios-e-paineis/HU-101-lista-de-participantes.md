# HU-101 — Lista de participantes · M · SY/OD

[Índice das HUs](../README.md) · [EP11 — Relatórios e Painéis](README.md)

**Como** produtor, **quero** listar, filtrar e exportar os participantes, **para** operar o evento.

<!-- telas -->
**Tela no protótipo:** E02 Participantes · R01 Relatórios

<a href="../../../imagens/prototipo/E02.png"><img src="../../../imagens/prototipo/E02.png" alt="E02 · Participantes" width="720"></a>

<a href="../../../imagens/prototipo/R01.png"><img src="../../../imagens/prototipo/R01.png" alt="R01 · Relatórios" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): E02 Participantes · R01 Relatórios e exportações

<a href="../../../imagens/prototipo-administracao/E02.png"><img src="../../../imagens/prototipo-administracao/E02.png" alt="E02 · Participantes (administracao.html)" width="720"></a>

<a href="../../../imagens/prototipo-administracao/R01.png"><img src="../../../imagens/prototipo-administracao/R01.png" alt="R01 · Relatórios e exportações (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (16/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): aba `Participantes` do painel do evento, um participante por ingresso comprado, com o filtro de sessão do topo. Colunas: participante (e-mail e CPF do comprador mascarado), sessão, tipo de entrada com o cupom usado, origem (Venda, Kit ou Cortesia, pelo cupom do ingresso), pedido e situação (Pago, Aguardando, Cancelado ou Presente, quando entrou na portaria). Reservas que nunca viraram pagamento ficam de fora. Busca por nome, CPF, e-mail ou nº do pedido; filtros por situação, origem e tipo de entrada; 50 por página. `Reenviar` manda o ingresso de novo ao participante e vai para a auditoria. `Exportar CSV` respeita os filtros, só aparece para Administrador, Produtor e Financeiro e fica na auditoria. O Financeiro só consulta. Faltam: respostas às perguntas ([HU-016](../EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md), ainda sem cadastro), corrigir nome, ver pedido, cancelar e o XLSX.

<a href="../../../imagens/aplicacao/APP-44-participantes.png"><img src="../../../imagens/aplicacao/APP-44-participantes.png" alt="Participantes na aplicação" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Colunas: nome, CPF (mascarado), e-mail, sessão, tipo de entrada, origem (venda, kit, cortesia), pedido, situação (Pago · Aguardando · Cancelado · Presente) e respostas às perguntas ([HU-016](../EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md)).
- Busca por nome, CPF, e-mail ou nº do pedido; filtros por sessão, tipo de entrada, origem e situação.
- Ações por participante: reenviar ingresso, corrigir nome, ver pedido, cancelar (vai para reembolsos).
- Exportação CSV/XLSX só para perfis autorizados ([HU-005](../EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)), registrada na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)).
