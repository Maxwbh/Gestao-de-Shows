# HU-199 — Resultado do evento por fonte · S · NV

[Índice das HUs](../README.md) · [EP09 — Financeiro e Recebimentos](README.md)

**Como** produtor ou financeiro, **quero** ver, para cada fonte (kit, ingressos e patrocínio), quanto entrou, quanto custa e quanto falta, **para** saber se o evento se paga e se os extras podem acontecer.

> **Origem (usuário, 31/12/2026):** mesma origem da [HU-198](HU-198-custos-do-evento.md). É insumo interno da M&S; nada vai para telas públicas. **Roadmap: Release 2.**

**Critérios de aceite**
- **Onde:** amplia `Financeiro › Recebimentos` ([HU-080](HU-080-painel-financeiro-do-evento.md)) com a seção "Resultado por fonte". Só os perfis com permissão de financeiro veem.
- **Receita por fonte:**
  - **Kit:** o valor pago nos kits menos os reembolsos, como no caixa dos kits ([HU-182](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md)).
  - **Ingressos:** o valor pago nos ingressos menos os reembolsos, incluindo a bilheteria ([HU-085](HU-085-vendas-presenciais.md)).
  - **Patrocínio:** os valores lançados como recebidos. Enquanto não houver cadastro de patrocínio fora do incentivo à cultura, este valor é lançado à mão, com descrição e data.
- **Para cada fonte:** receita, custo previsto e realizado ([HU-198](HU-198-custos-do-evento.md)), saldo (receita − custo) e "falta cobrir", quando o saldo é negativo. Fonte sem custo lançado mostra só a receita.
- **Total do evento:** soma das fontes, com o custo da fonte "Escola" à parte.
- **Público do kit e público pagante:** quantos ingressos foram comprados com cupom de kit de 100%, com cupom de kit parcial e sem cupom, em quantidade e em valor pago. Mostra quanto da lotação o kit ocupou e quanto o público pagante trouxe.
- **Extras:** lista dos custos marcados como extra, com a situação "Confirmado" ou "Depende de patrocínio" e quanto do patrocínio recebido já cobre cada um.
- **Filtros e exportação:** mesmo período e evento da tela de Recebimentos; CSV do resultado por fonte.
- **Valores:** sempre o valor pago pelo comprador, sem taxas do banco (decisão do usuário, 04/12/2026).

**Exemplo** (valores fictícios)

| Fonte | Receita | Custo previsto | Saldo |
|---|---|---|---|
| Kit | R$ 24.000,00 | R$ 22.000,00 | R$ 2.000,00 |
| Ingressos | R$ 31.000,00 | R$ 40.000,00 | Falta R$ 9.000,00 |
| Patrocínio | R$ 5.000,00 | R$ 8.000,00 (extras) | Falta R$ 3.000,00 |
