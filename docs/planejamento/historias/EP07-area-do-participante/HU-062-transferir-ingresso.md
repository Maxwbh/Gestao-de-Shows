# HU-062 — Transferir ingresso · C · SY

[Índice das HUs](../README.md) · [EP07 — Área do Participante](README.md)

> **Versão futura, sem previsão de lançamento** (decisão de 21/12/2026): não é essencial para o funcionamento do sistema. Veja o [roadmap](../../roadmap.md#versão-futura-sem-previsão-de-lançamento).

> **Fora do MVP (usuário, 09/12/2026):** "não permitir transferência na V1; deixar para a V3". No MVP o ingresso não pode ser transferido. Os critérios abaixo ficam como proposta para a Release 3; antes dela, decidir se o comprador pode pedir reembolso de ingresso transferido e se um ingresso recebido pode ser transferido de novo.

**Como** comprador, **quero** transferir um ingresso do meu pedido para outra pessoa pelo e-mail dela, **para** quando eu não puder ir.

**Critérios de aceite** (usuário, 09/12/2026)
- Em "Meus ingressos", o titular transfere um ingresso informando nome e e-mail de quem recebe, até **24 horas antes** da sessão (referência: troca de titularidade do Sympla).
- **A transferência vale na hora** (usuário, 09/12/2026): o ingresso passa para o e-mail de quem recebe. Quem já tem conta de comprador ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)) vê o ingresso em "Meus ingressos"; quem não tem recebe o ingresso por e-mail e um convite para criar a conta com esse e-mail.
- O QR Code antigo é invalidado e um novo vai para quem recebe, por e-mail e em "Meus ingressos". Meia-entrada exige que quem recebe também tenha direito (comprovação na portaria, [HU-074](../EP08-check-in-e-credenciamento/HU-074-alerta-de-meia-entrada.md)).
- Ingresso já usado, cancelado ou reembolsado não pode ser transferido. O administrador também transfere em Clientes e pedidos, com o mesmo prazo de 24 horas antes da sessão (usuário, 09/12/2026) ([HU-175](../EP15-cadastros-da-administracao/HU-175-clientes-e-pedidos.md)).
- A transferência não muda o pedido, o valor pago nem quem pode pedir reembolso (o comprador). Fica na auditoria.
