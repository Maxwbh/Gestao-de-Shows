# HU-182 — Caixa antecipado dos kits · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** produtor, **quero** ver quanto os compradores já pagaram pelos kits, por data, **para** planejar as contratações do espetáculo (local, iluminação, som) antes da venda de ingressos.

<!-- app -->
**Na aplicação** (19/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): a aba Kits (caixa antecipado) em `Financeiro › Recebimentos` mostra kits vendidos, valor pago e reembolsos por data, com acumulado e CSV; e os usos de cupons disponíveis (ilimitados à parte) comparados aos lugares livres de cada sessão, ou "Data e local a definir". Os pagos de kits e de ingressos ficam separados nos cartões do resultado.

<a href="../../../imagens/aplicacao/APP-92-caixa-dos-kits.png"><img src="../../../imagens/aplicacao/APP-92-caixa-dos-kits.png" alt="Caixa antecipado dos kits" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- O painel financeiro ([HU-080](../EP09-financeiro-e-recebimentos/HU-080-painel-financeiro-do-evento.md)) separa os kits dos ingressos avulsos.
- Para os kits, mostra: kits vendidos, **valor pago** pelos compradores e reembolsos, por data.
- O caixa mostra sempre o valor pago (usuário, 04/12/2026). Descontos e taxas do banco vêm do extrato do banco e não entram no produto: não há líquido de taxas nem parcelas futuras a receber.
- Mostra os usos restantes dos cupons (por desconto), para a escola estimar a procura; cupom com usos ilimitados aparece à parte, sem total. Eles valem para qualquer sessão; o painel compara o total com a capacidade livre de cada sessão ([HU-015](../EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)). É só informação: nenhum lugar fica reservado.
- **Público esperado** (usuário, 10/12/2026): o painel mostra "Usos de cupons disponíveis: N" (usos restantes dos cupons de usos limitados) como referência para a escola estimar o público e escolher local e data. O painel explica que esse saldo indica potencial de procura e que a escola também pode considerar a estimativa de público avulso. Enquanto o evento não tem sessão, aparece "Data e local a definir" no lugar da comparação com a capacidade; a mesma informação aparece na etapa Data e local ([HU-015](../EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)).
- Exportação em CSV dos valores pagos dos kits por data.
