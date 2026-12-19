# HU-064 — Ingresso na carteira digital · S · NV

[Índice das HUs](../README.md) · [EP07 — Área do Participante](README.md)

**Como** participante, **quero** adicionar o ingresso ao Apple Wallet/Google Wallet, **para** acessá-lo offline.

**Pedido do usuário** (19/12/2026): o e-mail dos ingressos traz o QR Code para a Carteira. Prioridade passou de C para S.

**Critérios de aceite**
- **No e-mail do ingresso** ([HU-056](../EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)), na tela Ingresso para entrada e em Meus ingressos: os botões oficiais `Adicionar à Carteira do Google` e `Adicionar à Apple Wallet`, um por participante.
- **O passe:** o mesmo QR Code assinado do ingresso (a portaria lê igual), nome do participante, evento, sessão (data, hora e abertura dos portões), local, tipo (Inteira ou Meia) e código curto. Logo e cor vêm da produtora ([HU-003](../EP01-contas-e-permissoes/HU-003-dados-da-produtora.md)).
- **Na hora certa:** o passe aparece na tela de bloqueio perto do horário da sessão e perto do local, quando o celular permite.
- **Mudanças:** adiamento atualiza a data no passe; cancelamento ou reembolso marca o passe como cancelado. Na Apple, isso exige o serviço de atualização de passes; até ele existir, o passe antigo fica no celular, mas a portaria recusa o QR de ingresso cancelado ([HU-070](../EP08-check-in-e-credenciamento/HU-070-check-in-por-qr-code.md)).
- **Sem dados do pedido:** sem CPF, valor ou meio de pagamento.
- **Configuração, não código** (cada produtora ou a M&S): Apple Developer Program (pago, anual) com Pass Type ID e certificado; Google Pay & Wallet Console com conta de emissor e conta de serviço. Sem essas credenciais, os botões não aparecem e o resto do e-mail segue igual. Os segredos ficam cifrados, como o token da Cobranca-API.

