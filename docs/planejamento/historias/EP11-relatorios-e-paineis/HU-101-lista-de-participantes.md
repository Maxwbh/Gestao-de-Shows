# HU-101 — Lista de participantes · M · SY/OD

[Índice das HUs](../README.md) · [EP11 — Relatórios e Painéis](README.md)

**Como** produtor, **quero** listar, filtrar e exportar os participantes, **para** operar o evento.

<!-- telas -->
**Tela no protótipo:** E02 Participantes · R01 Relatórios

<a href="../../../assets/telas/E02.png"><img src="../../../assets/telas/E02.png" alt="E02 · Participantes" width="720"></a>

<a href="../../../assets/telas/R01.png"><img src="../../../assets/telas/R01.png" alt="R01 · Relatórios" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao.html)): E02 Participantes · R01 Relatórios e exportações

<a href="../../../assets/telas/adm/E02.png"><img src="../../../assets/telas/adm/E02.png" alt="E02 · Participantes (administracao.html)" width="720"></a>

<a href="../../../assets/telas/adm/R01.png"><img src="../../../assets/telas/adm/R01.png" alt="R01 · Relatórios e exportações (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Colunas: nome, CPF (mascarado), e-mail, sessão, tipo de entrada, origem (venda, kit, cortesia), pedido, situação (Pago · Aguardando · Cancelado · Presente) e respostas às perguntas ([HU-016](../EP02-gestao-de-eventos/HU-016-perguntas-de-inscricao.md)).
- Busca por nome, CPF, e-mail ou nº do pedido; filtros por sessão, tipo de entrada, origem e situação.
- Ações por participante: reenviar ingresso, corrigir nome, ver pedido, cancelar (vai para reembolsos).
- Exportação CSV/XLSX só para perfis autorizados ([HU-005](../EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md)), registrada na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)).
