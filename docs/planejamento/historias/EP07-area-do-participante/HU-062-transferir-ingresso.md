# HU-062 — Transferir ingresso · M · SY

[Índice das HUs](../README.md) · [EP07 — Área do Participante](README.md)

**Como** comprador, **quero** transferir um ingresso do meu pedido para outra pessoa pelo e-mail dela, **para** quando eu não puder ir.

<!-- telas -->
**Tela no protótipo:** B10 Transferir ingresso

<a href="../../../assets/telas/B10-transferir.png"><img src="../../../assets/telas/B10-transferir.png" alt="B10 · Transferir ingresso: nome e e-mail de quem recebe" width="720"></a>

<a href="../../../assets/telas/B10-transferido.png"><img src="../../../assets/telas/B10-transferido.png" alt="B10 · Ingresso transferido; QR antigo deixa de valer" width="720"></a>

<!-- /telas -->

**Critérios de aceite** (usuário, 09/12/2026)
- Em "Meus ingressos", o titular transfere um ingresso informando nome e e-mail de quem recebe, até **24 horas antes** da sessão (referência: troca de titularidade do Sympla).
- **A transferência vale na hora** (usuário, 09/12/2026): o ingresso passa para o e-mail de quem recebe. Quem já tem conta de comprador ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)) vê o ingresso em "Meus ingressos"; quem não tem recebe o ingresso por e-mail e um convite para criar a conta com esse e-mail.
- O QR Code antigo é invalidado e um novo vai para quem recebe, por e-mail e em "Meus ingressos". Meia-entrada exige que quem recebe também tenha direito (comprovação na portaria, [HU-074](../EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md)).
- Ingresso já usado, cancelado ou reembolsado não pode ser transferido. O administrador também transfere em Clientes e pedidos, com o mesmo prazo de 24 horas antes da sessão (usuário, 09/12/2026) ([HU-175](../EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md)).
- A transferência não muda o pedido, o valor pago nem quem pode pedir reembolso (o comprador). Fica na auditoria.
