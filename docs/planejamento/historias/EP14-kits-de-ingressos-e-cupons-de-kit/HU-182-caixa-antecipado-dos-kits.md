# HU-182 — Caixa antecipado dos kits · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** produtor, **quero** ver quanto os compradores já pagaram pelos kits, por data, **para** planejar as contratações do espetáculo (local, iluminação, som) antes da venda de ingressos.

**Critérios de aceite**
- O painel financeiro ([HU-080](../EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md)) separa os kits dos ingressos avulsos.
- Para os kits, mostra: kits vendidos, **valor pago** pelos compradores e reembolsos, por data.
- O caixa mostra sempre o valor pago (usuário, 04/12/2026). Descontos e taxas do banco vêm do extrato do banco e não entram no produto: não há líquido de taxas nem parcelas futuras a receber.
- Mostra os usos restantes dos cupons (por desconto), para a escola estimar a procura; cupom com usos ilimitados aparece à parte, sem total. Eles valem para qualquer sessão; o painel compara o total com a capacidade livre de cada sessão ([HU-015](../EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)). É só informação: nenhum lugar fica reservado.
- **Público esperado** (usuário, 10/12/2026): o painel mostra "Público esperado pelos kits: N ingressos" (usos restantes dos cupons de usos limitados) para a escola escolher local e data que comportem esse público. Enquanto o evento não tem sessão, aparece "Data e local a definir" no lugar da comparação com a capacidade; a mesma informação aparece na etapa Data e local ([HU-015](../EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)).
- Exportação em CSV dos valores pagos dos kits por data.
