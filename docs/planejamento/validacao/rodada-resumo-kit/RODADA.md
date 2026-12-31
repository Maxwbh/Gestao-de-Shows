# Rodada de teste do Resumo do kit

Gerado por `rodada.js` em 2026-12-29 16:26 (UTC), na base de demonstração (dados fictícios). Evento: Mostra de Dança Contemporânea Expressar, Inteira R$ 50,00, venda de ingressos fechada. Tela de 1280 px.

**15 de 15 cenários conferem.**

| Cenário | Preenchido | Resultado |
|---|---|---|
| R01 Kit Expressar: 5 × 100% + 10 × a definir | Cupom 1: 5 × 100%<br>Cupom 2: 10 × A definir<br>Preço 150,00 · Kits 30 | Confere |
| R02 5 × 100% + 10 × 20% | Cupom 1: 5 × 100%<br>Cupom 2: 10 × 20%<br>Preço 250,00 · Kits 40 | Confere |
| R03 Um cupom de R$ 20 × 4 | Cupom 1: 4 × R$ 20,00<br>Preço 60,00 · Kits 10 | Confere |
| R04 100% × 5 + 10% com Quantidade vazia (ilimitado) | Cupom 1: 5 × 100%<br>Cupom 2: (vazio) × 10%<br>Preço 200,00 · Kits 20 | Confere |
| R05 Quantidade 0 = ilimitado | Cupom 1: 0 × 50%<br>Preço 100,00 · Kits 5 | Confere |
| R06 Desconto em R$ maior que a Inteira (R$ 80 × 2) | Cupom 1: 2 × R$ 80,00<br>Preço 50,00 · Kits 5 | Confere |
| R07 Três cupons, dois a definir | Cupom 1: 2 × 100%<br>Cupom 2: 3 × A definir<br>Cupom 3: 4 × A definir<br>Preço 90,00 · Kits 8 | Confere |
| R08 Percentual 150 (inválido) | Cupom 1: 5 × 150%<br>Preço 100,00 · Kits 5 | Confere |
| R09 Desconto em branco num cupom de % | Cupom 1: 5 × (vazio)%<br>Preço 100,00 · Kits 5 | Confere |
| R10 Quantidade com letras | Cupom 1: abc × 100%<br>Preço 100,00 · Kits 5 | Confere |
| R11 Preço e kits à venda vazios | Cupom 1: 5 × 100%<br>Preço (vazio) · Kits (vazio) | Confere |
| R12 Prefixo próprio | Cupom 1: 1 × 100%<br>Preço 30,00 · Kits 3 | Confere |
| R13 Venda do kit com datas próprias | Cupom 1: 1 × 100%<br>Preço 30,00 · Kits 3 | Confere |
| R14 Uso dos cupons com data de fim | Cupom 1: 1 × 100%<br>Preço 30,00 · Kits 3 | Confere |
| R15 Uso dos cupons com início e fim | Cupom 1: 1 × 100%<br>Preço 30,00 · Kits 3 | Confere |

## R01 Kit Expressar: 5 × 100% + 10 × a definir

![Resumo R01](R01.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| destaque | Gera 2 cupons por kit | Gera 2 cupons por kit | Sim |
| composicao | ≈ ^100% (ingresso gratuito) × 5 usos + desconto a definir × 10 usos | 100% (ingresso gratuito) × 5 usos + desconto a definir × 10 usos · cada uso vale 1 Inteira, em qualquer sessão | Sim |
| codigo | MOSTRA-XXXXX | MOSTRA-XXXXX | Sim |
| preco | R$ 150,00 | R$ 150,00 | Sim |
| potencial | ≈ 30 kits à venda · até R$ 4.500,00 | 30 kits à venda · até R$ 4.500,00 se todos venderem | Sim |
| maximo | Não dá para calcular: Cupom 2 sem desconto definido | Não dá para calcular: Cupom 2 sem desconto definido | Sim |
| conta | Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00 / Cupom 2: desconto a definir × 10 | Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00 / Cupom 2: desconto a definir × 10 | Sim |
| aviso | ≈ venda de ingressos não abre | Com desconto a definir, a venda de ingressos não abre até você definir em Kits. | Sim |
| previa | Inteira R$ 50,00 → paga R$ 0,00 por uso / (oculto) | Inteira R$ 50,00 → paga R$ 0,00 por uso / (oculto) | Sim |

## R02 5 × 100% + 10 × 20%

![Resumo R02](R02.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| destaque | Gera 2 cupons por kit | Gera 2 cupons por kit | Sim |
| composicao | ≈ 100% (ingresso gratuito) × 5 usos + 20% × 10 usos | 100% (ingresso gratuito) × 5 usos + 20% × 10 usos · cada uso vale 1 Inteira, em qualquer sessão | Sim |
| preco | R$ 250,00 | R$ 250,00 | Sim |
| potencial | ≈ até R$ 10.000,00 | 40 kits à venda · até R$ 10.000,00 se todos venderem | Sim |
| maximo | R$ 350,00 | R$ 350,00 | Sim |
| conta | Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00 / Cupom 2: 20% de R$ 50,00 × 10 = R$ 100,00 | Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00 / Cupom 2: 20% de R$ 50,00 × 10 = R$ 100,00 | Sim |
| aviso | (nada) | (nada) | Sim |
| previa | Inteira R$ 50,00 → paga R$ 0,00 por uso / Inteira R$ 50,00 → paga R$ 40,00 por uso | Inteira R$ 50,00 → paga R$ 0,00 por uso / Inteira R$ 50,00 → paga R$ 40,00 por uso | Sim |

## R03 Um cupom de R$ 20 × 4

![Resumo R03](R03.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| destaque | Gera 1 cupom por kit | Gera 1 cupom por kit | Sim |
| composicao | ≈ R$ 20,00 por ingresso × 4 usos | R$ 20,00 por ingresso × 4 usos · cada uso vale 1 Inteira, em qualquer sessão | Sim |
| maximo | R$ 80,00 | R$ 80,00 | Sim |
| conta | (nada) | (nada) | Sim |
| previa | Inteira R$ 50,00 → paga R$ 30,00 por uso | Inteira R$ 50,00 → paga R$ 30,00 por uso | Sim |

## R04 100% × 5 + 10% com Quantidade vazia (ilimitado)

![Resumo R04](R04.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| composicao | ≈ 10% × usos ilimitados | 100% (ingresso gratuito) × 5 usos + 10% × usos ilimitados · cada uso vale 1 Inteira, em qualquer sessão | Sim |
| maximo | Sem limite: Cupom 2 é ilimitado | Sem limite: Cupom 2 é ilimitado | Sim |
| conta | Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00 / Cupom 2: 10% de R$ 50,00 × ilimitado | Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00 / Cupom 2: 10% de R$ 50,00 × ilimitado | Sim |

## R05 Quantidade 0 = ilimitado

![Resumo R05](R05.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| composicao | ≈ 50% × usos ilimitados | 50% × usos ilimitados · cada uso vale 1 Inteira, em qualquer sessão | Sim |
| maximo | Sem limite: Cupom 1 é ilimitado | Sem limite: Cupom 1 é ilimitado | Sim |
| conta | Cupom 1: 50% de R$ 50,00 × ilimitado | Cupom 1: 50% de R$ 50,00 × ilimitado | Sim |

## R06 Desconto em R$ maior que a Inteira (R$ 80 × 2)

![Resumo R06](R06.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| maximo | R$ 100,00 | R$ 100,00 | Sim |
| previa | Inteira R$ 50,00 → paga R$ 0,00 por uso | Inteira R$ 50,00 → paga R$ 0,00 por uso | Sim |

## R07 Três cupons, dois a definir

![Resumo R07](R07.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| destaque | Gera 3 cupons por kit | Gera 3 cupons por kit | Sim |
| maximo | Não dá para calcular: Cupons 2 e 3 sem desconto definido | Não dá para calcular: Cupons 2 e 3 sem desconto definido | Sim |
| conta | Cupom 1: 100% de R$ 50,00 × 2 = R$ 100,00 / Cupom 2: desconto a definir × 3 / Cupom 3: desconto a definir × 4 | Cupom 1: 100% de R$ 50,00 × 2 = R$ 100,00 / Cupom 2: desconto a definir × 3 / Cupom 3: desconto a definir × 4 | Sim |
| aviso | ≈ venda de ingressos não abre | Com desconto a definir, a venda de ingressos não abre até você definir em Kits. | Sim |

## R08 Percentual 150 (inválido)

![Resumo R08](R08.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| maximo | Não dá para calcular: confira o desconto do Cupom 1 | Não dá para calcular: confira o desconto do Cupom 1 | Sim |
| conta | (nada) | (nada) | Sim |
| previa | (oculto) | (oculto) | Sim |

## R09 Desconto em branco num cupom de %

![Resumo R09](R09.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| maximo | Não dá para calcular: confira o desconto do Cupom 1 | Não dá para calcular: confira o desconto do Cupom 1 | Sim |
| conta | (nada) | (nada) | Sim |
| previa | (oculto) | (oculto) | Sim |

## R10 Quantidade com letras

![Resumo R10](R10.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| maximo | Não dá para calcular: confira a quantidade do Cupom 1 | Não dá para calcular: confira a quantidade do Cupom 1 | Sim |
| composicao | ≈ ^— ·  | — · cada uso vale 1 Inteira, em qualquer sessão | Sim |
| conta | (nada) | (nada) | Sim |

## R11 Preço e kits à venda vazios

![Resumo R11](R11.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| preco | — | — | Sim |
| potencial | (nada) | (nada) | Sim |
| maximo | R$ 250,00 | R$ 250,00 | Sim |

## R12 Prefixo próprio

![Resumo R12](R12.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| codigo | FEST27-XXXXX | FEST27-XXXXX | Sim |
| maximo | R$ 50,00 | R$ 50,00 | Sim |

## R13 Venda do kit com datas próprias

![Resumo R13](R13.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| venda | ≈ ^10/01/2027 10:00 a 10/02/2027 18:00$ | 10/01/2027 10:00 a 10/02/2027 18:00 | Sim |

## R14 Uso dos cupons com data de fim

![Resumo R14](R14.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| uso | Até 20/03/2027 23:00 | Até 20/03/2027 23:00 | Sim |

## R15 Uso dos cupons com início e fim

![Resumo R15](R15.png)

| Campo | Esperado | Mostrado | Confere |
|---|---|---|---|
| uso | 01/03/2027 08:00 a 20/03/2027 23:00 | 01/03/2027 08:00 a 20/03/2027 23:00 | Sim |
