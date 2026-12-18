# HU-175 — Clientes e pedidos · M · SY

[Índice das HUs](../README.md) · [EP15 — Cadastros da administração](README.md)

**Como** administrador ou produtor, **quero** localizar um cliente e seus pedidos, **para** resolver chamados (reenviar ingresso, corrigir nome, cancelar).

<!-- telas -->
**Tela no protótipo:** A04 Clientes e pedidos

<a href="../../../imagens/prototipo/A04.png"><img src="../../../imagens/prototipo/A04.png" alt="A04 · Clientes e pedidos" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): A04 Clientes e pedidos

<a href="../../../imagens/prototipo-administracao/A04.png"><img src="../../../imagens/prototipo-administracao/A04.png" alt="A04 · Clientes e pedidos (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Busca por nome, e-mail, CPF ou nº do pedido.
- Ficha do cliente: dados de contato, consentimentos ([HU-114](../EP12-administracao-do-sistema-e-lgpd/HU-114-gestao-de-consentimentos.md)), pedidos com situação, ingressos, kits e cupons.
- Ações: reenviar ingresso ou cupons, corrigir nome do participante (até o check-in), abrir reembolso, exportar os dados a pedido do titular (LGPD, [HU-066](../EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md)).
- Toda ação fica na auditoria.
- Mostrar contato mascarado na lista e revelar somente com permissão. Reenvio informa destinatário mascarado e registra resultado. Cancelamento e reembolso seguem [HU-082](../EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md). Correções e pedidos de privacidade registram motivo e responsável.
