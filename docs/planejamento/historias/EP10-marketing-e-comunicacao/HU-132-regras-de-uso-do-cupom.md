# HU-132 — Regras de uso do cupom · M · SY/NV

[Índice das HUs](../README.md) · [EP10 — Marketing e Comunicação](README.md)

**Como** produtor, **quero** limitar o uso do cupom, **para** controlar o custo da promoção.

<!-- telas -->
**Tela no protótipo:** C03 Mais opções do cupom

<a href="../../../imagens/prototipo/C03.png"><img src="../../../imagens/prototipo/C03.png" alt="C03 · Mais opções do cupom" width="720"></a>

<a href="../../../imagens/prototipo/C05.png"><img src="../../../imagens/prototipo/C05.png" alt="C05 · Cupom com faixa: 100% nos 2 primeiros usos, depois 20%" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (18/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): em `Mais opções`: válido de/até (dd/mm/aaaa hh:mm), limite total, usos por CPF, mínimo e máximo de ingressos no pedido ("Cupom vale para pedidos a partir de 3 ingressos"), tipos de ingresso e até 3 faixas por uso ("100% nos 2 primeiros usos · depois 20%"). As faixas travam depois do 1º uso e não combinam com R$ por pedido.
<!-- /app -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): C01 Cupons promocionais

<a href="../../../imagens/prototipo-administracao/C01.png"><img src="../../../imagens/prototipo-administracao/C01.png" alt="C01 · Cupons promocionais (administracao.html)" width="720"></a>

<!-- /telas-adm -->

**Critérios de aceite**
- Limites opcionais: total de usos, usos por CPF, quantidade mínima e máxima de ingressos no pedido, período de validade (início e fim).
- Restrição opcional a tipos de ingresso específicos.
- Opção de cupom válido para **vários eventos** da produtora.
- **Um cupom por ingresso, vários por pedido** (usuário, 09/12/2026): cada ingresso recebe no máximo um cupom; ingressos diferentes do mesmo pedido podem ter cupons diferentes, inclusive de kit e promocional ([HU-052](../EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md), [HU-164](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)).
- **Faixas de desconto** (usuário, 09/12/2026), opcionais: os primeiros usos do cupom têm um desconto e os demais, outro. As faixas contam no total do cupom, em todas as compras, e um uso devolvido libera a vaga da faixa.

```gherkin
Esquema do Cenário: Cupom com faixa de 100% nos 2 primeiros usos e 20% nos demais
Dado o cupom "DESCONTO100" com 2 usos a 100% e, depois, 20%, sem limite de usos
E a Inteira a R$ 80,00
E <usados> usos do cupom já feitos em outras compras
Quando o comprador aplica o cupom em <n> Inteiras
Então os descontos são <descontos>

Exemplos:
| usados | n | descontos                                  |
| 0      | 4 | R$ 80,00, R$ 80,00, R$ 16,00, R$ 16,00     |
| 1      | 3 | R$ 80,00, R$ 16,00, R$ 16,00               |
| 2      | 1 | R$ 16,00                                   |

Cenário: Duas compras disputam a última vaga da faixa de 100%
Dado o cupom "DESCONTO100" com 1 vaga restante a 100%
Quando duas compras aplicam o cupom ao mesmo tempo
Então só uma recebe 100% e a outra recebe 20%
```
- Usos de pedidos expirados ou cancelados são devolvidos ao saldo do cupom.
