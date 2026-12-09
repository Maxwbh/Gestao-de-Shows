# HU-018 — Cancelar evento · M · SY/NV

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** cancelar um evento, **para** encerrar vendas e reembolsar os compradores.

<!-- telas -->
**Tela no protótipo:** E05 (cancelar) Cancelar evento

<a href="../../../assets/telas/E05-cancelar.png"><img src="../../../assets/telas/E05-cancelar.png" alt="E05-cancelar · Cancelar evento" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao.html)): E05 Adiar ou cancelar

<a href="../../../assets/telas/adm/E05.png"><img src="../../../assets/telas/adm/E05.png" alt="E05 · Adiar ou cancelar (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Vendas, kits e cupons bloqueados imediatamente; reservas em andamento são liberadas e as cobranças em aberto canceladas na Cobranca-API.
- Reembolso integral de todos os ingressos pagos do evento, incluindo a taxa de conveniência, se tiver sido cobrada. Em pedido com ingressos de outros eventos, só os ingressos do evento cancelado são reembolsados (reembolso parcial do pedido; usuário, 09/12/2026). Kit: reembolso só se nenhum uso dos cupons foi feito, como na [HU-082](../EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md) (decisão de 04/12/2026). Devolução: Pix devolvido pela Cobranca-API; cartão pela fila de reembolsos ([HU-082](../EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)).
- Participantes e titulares de kits notificados pelo modelo "Evento cancelado" ([HU-173](../EP15-cadastros-da-administracao/HU-173-modelos-de-e-mail.md)).
- Exige perfil Administrador ou Produtor e confirmação com digitação do nome do evento; fica na auditoria.
- Acompanhamento: pedidos reembolsados, pendentes e com falha, com reprocessamento.
