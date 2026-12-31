# HU-082 — Gestão de reembolsos · M · NV

[Índice das HUs](../README.md) · [EP09 — Financeiro e Recebimentos](README.md)

**Como** produtor/financeiro, **quero** aprovar ou recusar pedidos de reembolso e reembolsar pedidos manualmente, **para** tratar exceções.

<!-- telas -->
**Tela no protótipo:** F02 Reembolsos

<a href="../../../imagens/prototipo/F02.png"><img src="../../../imagens/prototipo/F02.png" alt="F02 · Reembolsos" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): F02 Reembolsos

<a href="../../../imagens/prototipo-administracao/F02.png"><img src="../../../imagens/prototipo-administracao/F02.png" alt="F02 · Reembolsos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Financeiro › Reembolsos`. Fila com origem, valor, meio, prazo do CDC e situação, abas Pendentes, Fazer no banco, Concluídos, Recusados e Todos, busca e filtro de origem. Administrador e Financeiro aprovam, recusam (motivo obrigatório, enviado ao comprador) e concluem o cartão com o comprovante; o Produtor só vê. Pix devolvido pela Cobranca-API (`PUT /pix/recebidos/{e2eid}/devolucao/{id}`) com o id gravado antes da chamada e consulta pelo worker; falha tem `Tentar de novo`. `Reembolso manual` pelo número do pedido, por ingresso, com motivo. Tudo vai para o histórico e a auditoria.

<a href="../../../imagens/aplicacao/APP-81-reembolsos.png"><img src="../../../imagens/aplicacao/APP-81-reembolsos.png" alt="Reembolsos" width="720"></a>

<a href="../../../imagens/aplicacao/APP-82-reembolso-em-analise.png"><img src="../../../imagens/aplicacao/APP-82-reembolso-em-analise.png" alt="Reembolso em análise" width="720"></a>

<a href="../../../imagens/aplicacao/APP-83-reembolso-cartao.png"><img src="../../../imagens/aplicacao/APP-83-reembolso-cartao.png" alt="Reembolso de cartão para fazer no banco" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Fila com origem (pedido do comprador, adiamento, cancelamento do evento, manual), prazo do CDC art. 49 (7 dias da compra) e situação: Solicitado · Aprovado · Em processamento · Concluído · Recusado · Falhou.
- Reembolso parcial (por ingresso) e total. Ao reembolsar, o ingresso é cancelado e volta à venda.
- **Ingresso pago com cupom de kit** (usuário, 09/12/2026): o uso volta ao cupom se a venda de ingressos ainda estiver aberta; depois do fim das vendas, o uso não volta (os usos não gastos expiram, [HU-164](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)).
- Pix devolvido pela Cobranca-API. **Cartão:** a Cobranca-API ainda não tem estorno; até existir, o reembolso de cartão é marcado como "Fazer no banco" e concluído manualmente com comprovante.
- Recusa exige motivo, enviado ao comprador.
- Kit: reembolso do kit inteiro só se nenhum uso dos cupons do kit foi feito (usuário, 04/12/2026; mantido em 09/12/2026, também dentro dos 7 dias de arrependimento). Com algum uso, não há reembolso, nem parcial.
