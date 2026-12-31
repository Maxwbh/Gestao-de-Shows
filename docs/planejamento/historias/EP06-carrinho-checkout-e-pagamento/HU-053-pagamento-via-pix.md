# HU-053 — Pagamento via PIX · M · NV

[Índice das HUs](../README.md) · [EP06 — Carrinho, Checkout e Pagamento](README.md)

**Como** comprador, **quero** pagar com PIX (QR Code e copia-e-cola), **para** ter confirmação imediata.

<!-- telas -->
**Tela no protótipo:** S02 Conta de recebimento

<a href="../../../imagens/prototipo/S02.png"><img src="../../../imagens/prototipo/S02.png" alt="S02 · Conta de recebimento" width="720"></a>

<a href="../../../imagens/prototipo/K06-pagamento.png"><img src="../../../imagens/prototipo/K06-pagamento.png" alt="K06 · Etapa 3: pagamento com Pix" width="720"></a>

<a href="../../../imagens/prototipo/K06-pix.png"><img src="../../../imagens/prototipo/K06-pix.png" alt="K06 · Aguardando pagamento: QR Code e vencimento" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (10/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Gerar Pix` grava a cobrança antes de chamar o banco; QR Code, copia e cola com `Copiar código Pix`, valor, horário limite (15 min) e contagem; a tela consulta a situação a cada 5 s e vai para Compra confirmada. Recusa: "Não foi possível gerar o Pix" com `Tentar de novo`; sem resposta: "Gerando o Pix…", repetindo o mesmo txid. Hoje com o cliente falso da Cobranca-API; o C6 no sandbox vem a seguir.

<a href="../../../imagens/aplicacao/APP-26-pix.png"><img src="../../../imagens/aplicacao/APP-26-pix.png" alt="Pix aguardando pagamento" width="720"></a>
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S02 Conta de recebimento

<a href="../../../imagens/prototipo-administracao/S02.png"><img src="../../../imagens/prototipo-administracao/S02.png" alt="S02 · Conta de recebimento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Cobrança Pix dinâmica pela API do banco único da conta de recebimento (caminho On), com a chave Pix da conta ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)); a confirmação chega sozinha pelo aviso de pagamento da Cobranca-API ([HU-121](../EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)). Não há Pix com QR estático.
- O QR Code vale pelo prazo para pagar (padrão 15 minutos, [HU-050](HU-050-reserva-temporaria-no-carrinho.md)) (usuário, 09/12/2026); ao expirar, os ingressos voltam ao estoque.
- Tela do Pix: "Aguardando pagamento", QR Code, **Copiar código Pix**, valor e horário de vencimento. Confirmado o pagamento, muda sozinha para **Compra confirmada** com **Ver meus ingressos** (usuário, 04/12/2026).
- **Taxa do Pix (pesquisado em 03/12/2026):** no C6 o Pix é gratuito para conta PJ, inclusive no link de pagamento (recebimento na hora); a tarifa de R$ 0,35 por operação vale só para cartão. Fontes: [Link de Pagamento C6](https://www.c6bank.com.br/link-de-pagamento), [Pix gratuito para PJ](https://www.c6bank.com.br/blog/cliente-pj-do-c6-bank-tem-pix-gratuito-e-ilimitado). Conferir na tabela de tarifas do contrato da produtora; se houver tarifa, ela fica com a produtora (sem acréscimo ao comprador).
- **Falha ao gerar o Pix (revisão de 09/12/2026):** o pedido continua **reservado** até a API devolver o QR; só então passa a aguardando pagamento, com o vencimento do Pix. Enquanto não há QR, vale o prazo da reserva.
  - A cobrança é gravada como "criando", com o txid gerado pelo sistema, **antes** de chamar a API. A chamada usa esse txid, que torna a criação idempotente.
  - **Recusa da API:** "Não foi possível gerar o Pix", com **Tentar de novo** (nova cobrança, novo txid) ou outro meio de pagamento.
  - **Timeout ou erro do banco:** "Gerando o Pix…", com **Tentar de novo**. A nova tentativa repete com o **mesmo txid**, então nunca há duas cobranças no banco. Uma varredura retoma as cobranças paradas em "criando".
  - Se a reserva vencer antes do QR chegar, a cobrança é cancelada na API e o comprador vê "Sua reserva expirou".
- Ingresso emitido automaticamente após a confirmação ([HU-056](HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)).
