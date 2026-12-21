# HU-060 — Meus ingressos · M · SY

[Índice das HUs](../README.md) · [EP07 — Área do Participante](README.md)

**Como** comprador, **quero** ver meus pedidos e ingressos (futuros e passados), **para** acessá-los a qualquer momento.

<!-- telas -->
**Tela no protótipo:** B08 Meus ingressos

<a href="../../../imagens/prototipo/B08.png"><img src="../../../imagens/prototipo/B08.png" alt="B08 · Meus ingressos" width="720"></a>

<a href="../../../imagens/prototipo/B08-pix.png"><img src="../../../imagens/prototipo/B08-pix.png" alt="B08 · Aguardando pagamento (Pix)" width="720"></a>

<a href="../../../imagens/prototipo/B08-emitindo.png"><img src="../../../imagens/prototipo/B08-emitindo.png" alt="B08 · Emitindo ingresso" width="720"></a>

<a href="../../../imagens/prototipo/B08-comprovante.png"><img src="../../../imagens/prototipo/B08-comprovante.png" alt="B08 · Comprovante de pagamento" width="720"></a>

<a href="../../../imagens/prototipo/B08-offline.png"><img src="../../../imagens/prototipo/B08-offline.png" alt="B08 · Meus ingressos sem internet" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Meus ingressos lista os pedidos com Aguardando pagamento (link para o Pix), Reservado ou Confirmado, e cada ingresso com a sua situação: Emitindo ingresso ("Você não precisa fazer nada.") ou Disponível, com `Abrir ingresso` e `Baixar PDF`; se o e-mail falhou, o aviso aparece ao lado. Revisão de UX, 4ª rodada: `Abrir ingresso` é a ação principal por participante e `Baixar PDF`, a secundária (também na Compra confirmada); e-mail que falhou mostra "Tentaremos enviar novamente" enquanto a varredura ainda vai tentar (até 5 tentativas) e "Não vamos tentar de novo" depois disso, sem botão de reenvio manual, como no protótipo (`B08-emitindo`). Em 18/12/2026 (lote 4): ingressos agrupados por evento e sessão (um cartão por sessão, com data, local e cidade), próximas sessões primeiro e passadas recolhidas; pedidos em andamento no alto, com `Continuar o pedido` ou `Ver o Pix`.

<a href="../../../imagens/aplicacao/APP-28-meus-ingressos.png"><img src="../../../imagens/aplicacao/APP-28-meus-ingressos.png" alt="Meus ingressos" width="720"></a>
<!-- /app -->

**Critérios de aceite** (revisão do comprador e matriz de UX, 04/12/2026)
- **Onde fica:** menu do comprador logado, **Meus ingressos** ([HU-040](../EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md)). Também pelo link do e-mail de confirmação e pela tela de compra confirmada ("Ver meus ingressos").
- **Lista:** os próximos eventos primeiro, agrupados por evento e sessão; os passados em "Anteriores". Cada ingresso mostra evento, sessão (data e horário), local, participante, tipo (Inteira ou Meia), origem (ex.: "Cupom de kit EXPR26-G4T7K · R$ 0,00") e a situação.
- **Situação, sempre em texto:**
  - **Aguardando pagamento:** prazo do Pix ou do link e botão "Pagar agora". Ainda não há QR Code.
  - **Emitindo ingresso:** pagamento confirmado, ingresso sendo gerado; "você não precisa fazer nada" ([HU-122](../EP13-confirmacao-emissao-e-entrega/HU-122-recuperar-falhas-de-emissao-e-entrega.md)).
  - **Disponível:** botões **Abrir ingresso** ([HU-056](../EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)) e **Baixar PDF**. Ingresso aberto com internet fica salvo no aparelho e abre sem conexão, com "Salvo neste aparelho" ([HU-056](../EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)).
  - **Usado** (data e hora da entrada) e **Cancelado** (sem QR Code).
- Se o e-mail falhar, o ingresso continua aqui e no PDF, com o aviso "Não conseguimos enviar o e-mail. Seu ingresso está aqui."
- **Termos da interface:** **Ingresso para entrada** é a tela com o QR Code; **Comprovante de pagamento** é o registro financeiro do pedido (itens, descontos, total pago, meio de pagamento), aberto por um link no pedido.
- Ingresso de Meia lembra de levar o documento que comprova o direito.
- Ingressos comprados para outras pessoas aparecem na conta de quem comprou, com o nome de cada participante. Cancelar ou pedir reembolso segue a política ([HU-063](HU-063-solicitar-cancelamento-reembolso.md)). Eles aparecem também na conta do participante com o mesmo e-mail confirmado, só para abrir e baixar ([HU-067](HU-067-ingressos-em-meu-nome.md)).
- "Meus kits" ([HU-164](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)) é outro menu: lá ficam os cupons; aqui, só ingressos de uma sessão.
- Outra situação (revisão do comprador, 09/12/2026): **Pagamento expirado** (o prazo de 15 minutos acabou; os lugares e os usos de cupom foram liberados e o comprador pode comprar de novo, [HU-050](../EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md)). A situação "Transferido" só existe a partir da Release 3 ([HU-062](HU-062-transferir-ingresso.md)).
- Sem transferência de ingresso no MVP (Release 3, [HU-062](HU-062-transferir-ingresso.md)) (usuário, 09/12/2026).
