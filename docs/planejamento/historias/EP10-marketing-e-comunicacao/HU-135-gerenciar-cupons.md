# HU-135 — Gerenciar cupons (pausar, duplicar, editar) · M · SY

[Índice das HUs](../README.md) · [EP10 — Marketing e Comunicação](README.md)

**Como** produtor, **quero** pausar, reativar, duplicar e editar cupons, **para** ajustar promoções sem recriá-las.

<!-- telas -->
**Tela no protótipo:** C01 Lista de cupons

<a href="../../../imagens/prototipo/C01.png"><img src="../../../imagens/prototipo/C01.png" alt="C01 · Lista de cupons" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (18/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Painel › Cupons` lista os cupons promocionais e as cortesias dos eventos que a pessoa vê, com busca por código, filtros de evento, situação (Ativo, Agendado, Pausado, Esgotado, Expirado) e origem, usos/limite e a faixa em andamento. `Editar` e `Mais ações` (Pausar, Retomar, Duplicar). Pausar vale na hora para novas compras; a cópia nasce pausada com novo código. Mudar o desconto de um cupom já usado pede confirmação e só vale para os próximos pedidos. Tudo vai para a auditoria. Cortesias são geridas na aba do evento; cupons de kit, no kit. Falta a geração em massa ([HU-133](HU-133-geracao-de-cupons-em-massa.md)).

<a href="../../../imagens/aplicacao/APP-68-cupons.png"><img src="../../../imagens/aplicacao/APP-68-cupons.png" alt="Lista de cupons" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): C01 Cupons promocionais

<a href="../../../imagens/prototipo-administracao/C01.png"><img src="../../../imagens/prototipo-administracao/C01.png" alt="C01 · Cupons promocionais (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Pausar impede novos usos imediatamente; pedidos já pagos não são afetados.
- Edição de desconto em um cupom já usado exige confirmação e não altera pedidos existentes.
- Lista de cupons com busca por código e filtro por status (ativo, pausado, expirado, esgotado).
