# HU-003 — Dados da produtora · M · NV

[Índice das HUs](../README.md) · [EP01 — Contas e Permissões](README.md)

**Como** administrador do sistema, **quero** cadastrar os dados da produtora, **para** que apareçam no site, nos ingressos, nos e-mails e nos documentos.

<!-- telas -->
**Tela no protótipo:** S01 Produtora

<a href="../../../imagens/prototipo/S01.png"><img src="../../../imagens/prototipo/S01.png" alt="S01 · Produtora" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (11/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Configurações › Produtora, só para o Administrador, com razão social, nome fantasia, CNPJ validado, contato, endereço, site, cor de destaque e auditoria. `Buscar CNPJ` traz os dados da Receita Federal pela BrasilAPI e `Buscar endereço` usa o CEP. Ainda sem logo e redes sociais.

<a href="../../../imagens/aplicacao/APP-40-produtora.png"><img src="../../../imagens/aplicacao/APP-40-produtora.png" alt="Dados da produtora" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S01 Produtora

<a href="../../../imagens/prototipo-administracao/S01.png"><img src="../../../imagens/prototipo-administracao/S01.png" alt="S01 · Produtora (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- A instalação tem **uma única produtora**; não há cadastro de outras organizações.
- Campos: razão social*, nome fantasia*, CNPJ* (validado; numérico ou alfanumérico, IN RFB 2.229/2024 — usuário, 11/12/2026), inscrição municipal, e-mail de contato*, telefone/WhatsApp, endereço com CEP, site e redes sociais, logo (PNG/SVG até 1 MB) e cor de destaque.
- O nome fantasia e o logo aparecem no cabeçalho do site, no ingresso em PDF e no rodapé dos e-mails.
- E-mail de contato recebe cópia de avisos críticos (falha de pagamento, falha de entrega, conta de recebimento com erro).
- Sem taxa de conveniência: o produto não cobra taxa (usuário, 11/12/2026; [HU-055](../EP06-carrinho-checkout-e-pagamento/HU-055-taxa-de-conveniencia.md)).
- Alterações ficam na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)).
