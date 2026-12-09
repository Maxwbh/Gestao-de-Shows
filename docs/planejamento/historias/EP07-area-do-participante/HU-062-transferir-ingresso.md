# HU-062 — Transferir ingresso · M · SY

[Índice das HUs](../README.md) · [EP07 — Área do Participante](README.md)

**Como** participante, **quero** transferir meu ingresso para outra pessoa pelo e-mail dela, **para** quando eu não puder ir.

<!-- telas -->
**Tela no protótipo:** B10 Transferir ingresso

<a href="../../../assets/telas/B10-transferir.png"><img src="../../../assets/telas/B10-transferir.png" alt="B10 · Transferir ingresso: nome e e-mail de quem recebe" width="720"></a>

<a href="../../../assets/telas/B10-transferido.png"><img src="../../../assets/telas/B10-transferido.png" alt="B10 · Ingresso transferido; QR antigo deixa de valer" width="720"></a>

<!-- /telas -->

**Critérios de aceite** (usuário, 09/12/2026)
- Em "Meus ingressos", o titular transfere um ingresso informando nome e e-mail de quem recebe, até **24 horas antes** da sessão (referência: troca de titularidade do Sympla).
- Quem recebe precisa ter conta de comprador ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)); sem conta, recebe um convite e o ingresso fica pendente até a conta ser criada (ou até 24 h antes da sessão, quando volta ao titular).
- O QR Code antigo é invalidado e um novo vai para quem recebe, por e-mail e em "Meus ingressos". Meia-entrada exige que quem recebe também tenha direito (comprovação na portaria, [HU-074](../EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md)).
- Ingresso já usado, cancelado ou reembolsado não pode ser transferido. O administrador também transfere em Clientes e pedidos ([HU-175](../EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md)).
- A transferência não muda o pedido, o valor pago nem quem pode pedir reembolso (o comprador). Fica na auditoria.
