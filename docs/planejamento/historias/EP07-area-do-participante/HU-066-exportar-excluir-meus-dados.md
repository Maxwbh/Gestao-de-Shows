# HU-066 — Exportar/excluir meus dados · M · NV (LGPD)

[Índice das HUs](../README.md) · [EP07 — Área do Participante](README.md)

> **Versão futura, sem previsão de lançamento** (decisão de 21/12/2026): o lote de LGPD fica para o futuro, sem montar agora. Veja o [roadmap](../../roadmap.md#versão-futura-sem-previsão-de-lançamento).

**Como** usuário, **quero** baixar meus dados e solicitar exclusão da conta, **para** exercer meus direitos pela LGPD.

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): A04 Clientes e pedidos · S08 Auditoria e privacidade

<a href="../../../imagens/prototipo-administracao/A04.png"><img src="../../../imagens/prototipo-administracao/A04.png" alt="A04 · Clientes e pedidos (administracao.html)" width="720"></a>

<a href="../../../imagens/prototipo-administracao/S08.png"><img src="../../../imagens/prototipo-administracao/S08.png" alt="S08 · Auditoria e privacidade (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite** (revisão do comprador, 09/12/2026)
- Em "Minha conta", **Baixar meus dados** gera um arquivo (JSON e CSV) com conta, pedidos, ingressos, kits, cupons e consentimentos, enviado por link que expira em 24 h.
- **Sem anonimização no MVP** (usuário, 09/12/2026): "Excluir minha conta" e a anonimização dos dados (nome, e-mail, celular e CPF) ficam para o futuro, sem release definida. Pedido de exclusão que chegar é registrado na [HU-180](../EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) e tratado fora do sistema.
- A solicitação entra no acompanhamento da [HU-180](../EP15-cadastros-da-administracao/HU-180-acompanhar-solicitacoes-de-privacidade.md) e fica na auditoria.
