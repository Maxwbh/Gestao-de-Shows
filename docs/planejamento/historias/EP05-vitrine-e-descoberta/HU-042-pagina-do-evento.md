# HU-042 — Página do evento · M · SY

[Índice das HUs](../README.md) · [EP05 — Vitrine e Descoberta](README.md)

**Como** visitante, **quero** ver na página do evento descrição, data, local com endereço e localização, ingressos disponíveis com preços, classificação, políticas e produtor, **para** decidir a compra.

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Com a venda de ingressos aberta, a página do evento mostra a escolha de sessão (com Disponível, Últimos ingressos ou Esgotado em texto) e a quantidade por tipo de entrada, até o limite por pedido. `Adicionar ao carrinho` funciona sem conta. Em 15/12/2026 ganhou os botões − e +, o total que muda sozinho, as formas de pagamento da Conta de recebimento (com "em até 12x" quando o cartão está ativado), a política do evento, o local com `Ver no mapa` e "Sobre o produtor". Faltam `Adicionar à agenda`, `Compartilhar` e o `?cupom=` no link. Em 18/12/2026 (lote 4): no celular, `Escolher ingressos` logo abaixo do título, com o menor preço, leva ao quadro de compra (`Ver kits` no evento só idealizado). Em 18/12/2026: o bloco Local mostra Acessibilidade, Estacionamento e Observações do cadastro do local, quando preenchidos.

<a href="../../../imagens/aplicacao/APP-21-pagina-com-compra.png"><img src="../../../imagens/aplicacao/APP-21-pagina-com-compra.png" alt="Página do evento com a compra" width="720"></a>

Desde 17/12/2026, cada sessão mostra "Vendas até dd/mm às HH:MM" quando a venda de ingressos tem data de fim antes do início dela.
<!-- /app -->

**Critérios de aceite**
- Exibir o preço final do ingresso, sem taxas adicionais (o produto não cobra taxa de conveniência).
- Metadados Open Graph para compartilhamento em redes sociais.
- Página responsiva e com tempo de carregamento < 2,5 s (LCP) em 4G.
- Mostra o estado da venda de ingressos em texto ("Ingressos a partir de dd/mm/aaaa hh:mm", "Vendas encerradas") ([HU-181](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) e as sessões com a disponibilidade, antes da escolha entre Inteira e Meia ([HU-015](../EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)). Não mostra kits: não existe venda de kit no evento; os kits ficam na vitrine de kits ([HU-197](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-197-vitrine-de-kits.md)) (usuário, 30/12/2026).
- Um link com cupom (`?cupom=`) abre esta página com o cupom guardado; se a venda de ingressos ainda não abriu, mostra quando abre (revisão do comprador, 04/12/2026).
- Mostra a **política do evento** (cancelamento e reembolso, sem transferência, meia-entrada) ([HU-019](../EP02-gestao-de-eventos/HU-019-politica-do-evento.md)) e a nota "Crianças até 2 anos não pagam e não precisam de ingresso (no colo do responsável)" ([HU-030](../EP04-ingressos/HU-030-tipos-de-ingresso.md)) (revisão do comprador, 09/12/2026).
