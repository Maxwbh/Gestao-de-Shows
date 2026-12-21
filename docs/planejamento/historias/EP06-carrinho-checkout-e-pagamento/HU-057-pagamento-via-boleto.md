# HU-057 — Pagamento via boleto · S · SY

[Índice das HUs](../README.md) · [EP06 — Carrinho, Checkout e Pagamento](README.md)

> **Versão futura, sem previsão de lançamento** (decisão de 21/12/2026): não é essencial para o funcionamento do sistema. Veja o [roadmap](../../roadmap.md#versão-futura-sem-previsão-de-lançamento).

> Fora do MVP (usuário, 09/12/2026): Release 2. No MVP o comprador paga com Pix ou cartão.

**Como** comprador, **quero** pagar com boleto, **para** quando não tenho cartão nem Pix.

<!-- telas -->
**Tela no protótipo:** S02 Conta de recebimento

<a href="../../../imagens/prototipo/S02.png"><img src="../../../imagens/prototipo/S02.png" alt="S02 · Conta de recebimento" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): S02 Conta de recebimento

<a href="../../../imagens/prototipo-administracao/S02.png"><img src="../../../imagens/prototipo-administracao/S02.png" alt="S02 · Conta de recebimento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Só aparece se o boleto estiver ativo na conta de recebimento para a venda em curso, kit ou ingresso ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)), e até X dias antes do evento (padrão 7).
- Boleto registrado pela API do banco único da conta de recebimento (caminho On), com o convênio e a carteira da conta ([HU-007](../EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md)), sem arquivo de remessa CNAB; o comprador recebe a linha digitável e o PDF por e-mail.
- **Reserva do boleto** (decidido em 03/12/2026): o pedido não usa a reserva de 5 min; os ingressos ficam reservados até o vencimento (padrão 1 dia útil) + compensação (até 3 dias úteis). Sem pagamento, o boleto é baixado e os ingressos voltam à venda.
- Confirmação pelo aviso de liquidação da Cobranca-API ([HU-121](../EP13-confirmacao-emissao-e-entrega/HU-121-confirmar-pagamentos-de-forma-consistente.md)).
