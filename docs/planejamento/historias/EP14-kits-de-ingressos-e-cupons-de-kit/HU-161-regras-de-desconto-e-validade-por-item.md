# HU-161 — Regras de desconto e validade por item do kit · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** administrador, **quero** definir para cada item do kit o desconto e o período em que o cupom pode ser usado, **para** montar as condições combinadas com cada cliente.

<!-- telas -->
**Tela no protótipo:** K02 Novo kit

<a href="../../../imagens/prototipo/K02.png"><img src="../../../imagens/prototipo/K02.png" alt="K02 · Novo kit" width="720"></a>

<a href="../../../imagens/prototipo/K02-datas-invertidas.png"><img src="../../../imagens/prototipo/K02-datas-invertidas.png" alt="K02 · Datas invertidas: erro no campo e composição preservada" width="720"></a>

<a href="../../../imagens/prototipo/K02-ilimitado.png"><img src="../../../imagens/prototipo/K02-ilimitado.png" alt="K02 · Novo kit com cupom de 100% (5 usos) e cupom de 10% com usos ilimitados" width="720"></a>

<!-- /telas -->

<!-- telas-adm -->
**Demonstração da administração** ([administracao.html](../../../../prototipo/administracao/administracao.html)): K01 Kits do evento

<a href="../../../imagens/prototipo-administracao/K01.png"><img src="../../../imagens/prototipo-administracao/K01.png" alt="K01 · Kits do evento (administracao.html)" width="720"></a>

<!-- /telas-adm -->

<!-- app -->
**Na aplicação** (17/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): cada linha da composição tem os usos (ou ilimitado) e o tipo: percentual de 1 a 100, R$ por ingresso ou a definir, com a prévia "Inteira R$ 50,00 → paga R$ 40,00 por uso". O período de uso dos cupons é "Até o fim da venda de ingressos" (padrão) ou início e/ou fim, gravado em cada item (até, de … a … ou a partir de); fim antes do início, ou depois da última sessão, é recusado, e a lista "Para salvar, corrija:" reúne os erros. Os cupons gerados só valem na Inteira.

<a href="../../../imagens/aplicacao/APP-53-kit-novo.png"><img src="../../../imagens/aplicacao/APP-53-kit-novo.png" alt="Composição e validade na aplicação" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Tipos de desconto: **Percentual (até 100%)**, **Valor fixo (R$) por ingresso** e **A definir** ([HU-162](HU-162-desconto-a-definir.md)). Cupom de 100% faz o pedido sair por R$ 0,00, mas continua sendo uma compra.
- Um item pode ser marcado como **desconto extra** (ex.: o 10% do Exemplo 1): gera cupom adicional para comprar mais ingressos, fora da quantidade de ingressos do kit.
- Tipos de validade: **até a data X**, **de x a y**, **a partir da data z** e **sem prazo** (até o fim das vendas do evento).
- Usos não gastos no fim da validade ou das vendas expiram, sem reembolso nem crédito, inclusive os de 100% (usuário, 04/12/2026).
- Validações: data final depois da inicial; nenhuma validade depois da última sessão do evento. Com o evento sem sessão (usuário, 10/12/2026), a validade não é comparada com as sessões. Quando as sessões são cadastradas, a tela de sessões e o painel de kits avisam cada kit com validade que termina antes da abertura da venda de ingressos ou depois da última sessão; o administrador ajusta ou cria outro kit. Por isso a opção padrão é **sem prazo** (até o fim das vendas).
- O formulário separa **período de venda do kit** e **período de uso dos cupons** ("Até o fim da venda de ingressos" ou início e fim). Datas invertidas deixam os campos em vermelho com a mensagem ao lado, mantêm a composição preenchida e desativam "Revisar e salvar" com a lista "Para salvar, corrija:".
- O Kit Expressar (nos dois estados de X) e os 5 exemplos adicionais passam pelo mesmo esquema de teste:
```gherkin
Esquema do Cenário: Configurações de kit suportadas pelo cadastro
Dado um kit cadastrado com os itens "<itens>", desconto "<desconto>" e validade "<validade>"
Quando o kit é vendido
Então são gerados <cupons> cupons com <usos> usos
E uma compra de 1 ingresso "<ingresso>" em "<data_uso>", com o cupom incluído na tela de compra, resulta em "<resultado>"

Exemplos:
| exemplo                 | itens               | desconto         | validade          | cupons | usos            | data_uso | ingresso | resultado                                       |
| Expressar (gratuito)    | 5 usos + 10 usos    | 100% / 20%       | sem prazo         | 2      | 5 + 10          | 15/11    | Inteira  | R$ 0,00 (cupom de 100%)                         |
| Expressar (Meia)        | 5 usos + 10 usos    | 100% / 20%       | sem prazo         | 2      | 5 + 10          | 15/11    | Meia     | recusado: Cupom não disponível para esta compra |
| Expressar (X=20%)       | 5 usos + 10 usos    | 100% / 20%       | sem prazo         | 2      | 5 + 10          | 15/11    | Inteira  | 20% de desconto (Inteira R$ 80,00 → R$ 64,00)   |
| Expressar (X a definir) | 5 usos + 10 usos    | 100% / a definir | sem prazo         | 2      | 5 + 10          | 15/11    | Inteira  | recusado: venda de ingressos não aberta         |
| 1                       | 5 usos + extra      | 100% / 10%       | extra até 01/12   | 2      | 5 + ilimitado   | 15/11    | Inteira  | R$ 0,00 (cupom de 100%)                         |
| 2                       | 5 usos              | 10%              | 10/11 a 30/11     | 1      | 5               | 01/12    | Inteira  | recusado: fora do período                       |
| 3                       | 3 usos              | 5%               | a partir de 01/12 | 1      | 3               | 20/11    | Inteira  | recusado: válido a partir de 01/12              |
| 4                       | 3 usos              | a definir        | até 10/12         | 1      | 3               | 01/12    | Inteira  | recusado: venda de ingressos não aberta         |
| 5                       | 2 usos              | 100%             | sem prazo         | 1      | 2               | 15/11    | Meia     | recusado: Cupom não disponível para esta compra |
```
- Desconto percentual calculado sobre o preço do ingresso no momento da compra (usuário, 04/12/2026).
- Um kit novo, diferente dos exemplos (ex.: 4 ingressos Inteira com R$ 20,00 de desconto até 30/11), também é aceito.
