# HU-200 — Simulador de preço do ingresso e do kit · S · NV

[Índice das HUs](../README.md) · [EP09 — Financeiro e Recebimentos](README.md)

**Como** produtor ou financeiro, **quero** simular o preço mínimo da Inteira e do kit a partir dos custos, da lotação e dos cupons de kit, **para** definir preços que cubram o evento.

> **Origem (usuário, 31/12/2026):** mesma origem da [HU-198](HU-198-custos-do-evento.md). A escola explica que os ingressos gratuitos dos kits não cobrem sozinhos os custos pagos pelos ingressos. O simulador mostra isso em número. É insumo interno da M&S; nada vai para telas públicas. **Roadmap: Release 2.**

**Critérios de aceite**
- **Só administração:** a tela fica em `Financeiro › Simulador de preço`, por evento, para os perfis com permissão de financeiro.
- **O sistema calcula, a escola decide:** o simulador não muda preço nenhum. Ele mostra resultados; o preço continua sendo definido no cadastro do ingresso e do kit.
- **Parâmetros, todos editáveis:**
  - **Custo a cobrir pelos ingressos e pelo kit:** vem da [HU-198](HU-198-custos-do-evento.md), por fonte. Pode ser sobrescrito na simulação.
  - **Lugares:** número de sessões e capacidade de cada sessão, vindos das sessões cadastradas quando existirem.
  - **Kits:** kits vendidos ou previstos, e os cupons de cada kit com os usos e o desconto (ex.: 100% × 5 usos e 20% × 10 usos).
  - **Uso previsto dos cupons parciais:** quantos desses usos a escola espera (0% a 100%).
  - **Proporção de meia-entrada:** percentual digitado pela escola. O simulador não fixa regra legal.
  - **Taxa estimada** (opcional; decisão do usuário, 31/12/2026: "Pode entrar"): taxa média (%) digitada pela escola, usada só na simulação para descontar da receita esperada. Não entra no caixa, em Recebimentos nem no resultado; as taxas reais do banco continuam fora do produto (decisão de 04/12/2026).
  - **Ocupação dos lugares restantes:** um ou mais cenários (ex.: 60%, 80% e 100%).
- **Resultados:**
  - **Preço mínimo da Inteira** para cobrir o custo dos ingressos, em cada cenário de ocupação, arredondado para cima no centavo.
  - **Preço mínimo do kit** para cobrir o custo do kit com os kits previstos.
  - **Quanto os lugares dos kits ocupam** da lotação e quanto deixam de pagar.
  - **Com um preço digitado:** se a escola digitar um preço da Inteira, o simulador mostra a receita esperada e quanto sobra ou falta em cada cenário.
- **Conta à vista:** abaixo do resultado, a conta passo a passo ("1.000 lugares − 400 dos cupons de 100% = 600 lugares pagos…").
- **Simulações salvas:** a escola pode salvar uma simulação com nome e data e comparar até 3. Salvar não altera preço nem custo.
- **Evento idealizado:** a simulação funciona antes de haver sessão, com lugares e sessões digitados à mão.

**Esquema do Cenário: preço mínimo da Inteira** (valores fictícios, sem taxa estimada)

- **Dado** custo a cobrir pelos ingressos de R$ 40.000,00, 2 sessões de 500 lugares, 80 kits com cupom de 100% × 5 usos, uso previsto dos cupons parciais de 0% e 40% de meia-entrada
- **Quando** a ocupação dos lugares restantes é `<ocupação>`
- **Então** o preço mínimo da Inteira é `<preço>`

| ocupação | lugares pagos | equivalente em Inteiras | preço |
|---|---|---|---|
| 100% | 600 | 480 | R$ 83,34 |
| 80% | 480 | 384 | R$ 104,17 |

Conta: 1.000 lugares − 400 dos cupons de 100% = 600 lugares; 60% Inteira e 40% Meia equivalem a 0,8 Inteira por lugar.

**Cenário: taxa estimada** (valores fictícios)
- **Dado** o mesmo cenário de 100% de ocupação e taxa estimada de 5%
- **Então** o preço mínimo da Inteira é R$ 87,72 (R$ 40.000,00 ÷ 480 ÷ 0,95, arredondado para cima)
- **E** nenhum valor de Recebimentos ou do resultado muda

**Cenário: preço mínimo do kit** (valores fictícios)
- **Dado** custo a cobrir pelo kit de R$ 24.000,00 e 80 kits previstos
- **Então** o preço mínimo do kit é R$ 300,00

**Decisões em aberto**
- **Meia-entrada:** a proporção é só um parâmetro digitado. Nenhuma regra legal entra no cálculo sem confirmação do usuário.
