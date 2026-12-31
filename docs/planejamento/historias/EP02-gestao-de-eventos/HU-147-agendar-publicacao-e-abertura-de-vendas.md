# HU-147 — Agendar publicação e abertura de vendas · M · SY

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** agendar data/hora para publicar o evento e para abrir as vendas, **para** coordenar com a divulgação.

> Promovida a **M** em 03/12/2026: a Expressar agenda a abertura e o fechamento da venda de kits e da venda de ingressos ([HU-181](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)).

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Publicação agendada na etapa 4, com `Cancelar agendamento`; o worker publica a cada minuto os eventos com a hora chegada, se o checklist ainda deixar. Datas de venda sugeridas a partir da 1ª sessão (kits 90 dias antes por 30 dias; ingressos 39 dias antes). Venda por data que chega antes da publicação só abre quando o evento é publicado. Falta a notificação ao produtor.

<a href="../../../imagens/aplicacao/APP-63-agendar-e-so-por-link.png"><img src="../../../imagens/aplicacao/APP-63-agendar-e-so-por-link.png" alt="Publicação agendada e Só por link na etapa 4" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- Evento pode ser publicado com vendas fechadas, mostrando a data de abertura (ex.: "Ingressos a partir de dd/mm/aaaa hh:mm", [HU-181](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)).
- Publicação e abertura acontecem automaticamente na hora agendada, com notificação ao produtor.
- Sugestão de datas no assistente (padrão da Expressar, 04/12/2026), editável: venda de kits abre 90 dias antes da 1ª sessão e fica 30 dias aberta; venda de ingressos abre 30 a 40 dias antes e vai até o início de cada sessão. Exemplo 2026: kits de 20/09/2026 10:00 a 20/10/2026 23:59; ingressos a partir de 10/11/2026 10:00.
- **Sem sessão cadastrada** (usuário, 10/12/2026): não há sugestão de datas. A venda de kits fica manual ou com as datas que o administrador digitar; a venda de ingressos não pode ser agendada até haver data e local ("Informe data e local para agendar a venda de ingressos"). Quando a primeira sessão é cadastrada, o assistente sugere a abertura da venda de ingressos.
- Um fechamento manual tem prioridade sobre o agendamento até alguém abrir de novo ou mudar o modo ([HU-181](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)). Se a data de abertura chegar antes de o evento ser publicado, a venda só abre quando o evento for publicado.
