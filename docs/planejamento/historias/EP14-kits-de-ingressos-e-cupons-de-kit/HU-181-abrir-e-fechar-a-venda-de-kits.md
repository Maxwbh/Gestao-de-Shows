# HU-181 — Abrir e fechar a venda de kits e de ingressos · M · NV

[Índice das HUs](../README.md) · [EP14 — Kits de ingressos e cupons de kit](README.md)

**Como** produtor, **quero** controlar separadamente quando a venda de kits e a venda de ingressos estão abertas, manualmente ou por data, **para** vender os kits primeiro e fazer caixa antes de contratar o espetáculo.

> Origem: processo da Escola de Dança Expressar (cliente foco, 03/12/2026). Normalmente a venda de kits abre cerca de 90 dias antes do espetáculo e dura cerca de 30 dias; depois abre a venda de ingressos, 30 a 40 dias antes (usuário, 04/12/2026). **O calendário não é fixo**: o administrador decide (decisão de 03/12/2026). Como a venda de kits vem antes, o ingresso não precisa estar cadastrado para publicar o evento e vender kits. Na venda dos kits o evento está só idealizado: sem data, local nem capacidade; eles são definidos depois, com o dinheiro e o público esperado dos kits (usuário, 10/12/2026).

<!-- telas -->
**Tela no protótipo:** E01 Painel do evento · Página e vendas

<a href="../../../imagens/prototipo/E01-lancamento.png"><img src="../../../imagens/prototipo/E01-lancamento.png" alt="E01 · Lançamento: página publicada, vendas agendadas" width="720"></a>

<a href="../../../imagens/prototipo/E01-so-kits.png"><img src="../../../imagens/prototipo/E01-so-kits.png" alt="E01 · Abrir só a venda de kits" width="720"></a>

<a href="../../../imagens/prototipo/E01-bloqueio.png"><img src="../../../imagens/prototipo/E01-bloqueio.png" alt="E01 · Antes de publicar: motivos que impedem abrir as vendas" width="720"></a>

<a href="../../../imagens/prototipo/E01-idealizado.png"><img src="../../../imagens/prototipo/E01-idealizado.png" alt="E01 · Painel na fase de kits: ingressos não podem abrir sem data e local" width="720"></a>

<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Na etapa 4, cada venda (kits e ingressos) fica fechada, aberta ou por data, com selo Aberta/Agendada/Fechada e "Não pode abrir: …" com o motivo. Requisitos: kit e conta testada para kits; ingresso ativo, nenhum kit com desconto a definir e conta para ingresso pago. Cada mudança vai para a auditoria. Faltam os cartões do painel do evento (E01) e o e-mail aos titulares de kit. Em 11/12/2026: a venda de ingressos também exige data, local e capacidade e ao menos 1 imagem. A 1ª abertura da venda de ingressos (pelo botão, ao publicar ou na data, conferida a cada minuto pelo worker) é registrada uma vez e manda a cada titular de kit com usos restantes o e-mail "Venda de ingressos aberta", com os códigos, os usos e o link de compra.

<a href="../../../imagens/aplicacao/APP-12-revisar.png"><img src="../../../imagens/aplicacao/APP-12-revisar.png" alt="Vendas na etapa Revisar e publicar" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- O evento tem dois controles independentes: **Venda de kits** e **Venda de ingressos**. Cada um tem dois modos:
  - **Manual:** botões "Abrir venda" e "Fechar venda", que valem na hora.
  - **Agendar abertura** (na tela; antes "Por data"): início e fim (data e hora). A venda abre e fecha sozinha nesses horários ([HU-147](../EP02-gestao-de-eventos/HU-147-agendar-publicacao-e-abertura-de-vendas.md)).
- O administrador pode trocar de modo a qualquer momento. Um "Fechar venda" manual vale mesmo dentro do período agendado, até alguém abrir de novo ou mudar o modo.
- "Abrir venda" manual é permitido mesmo depois do fim do período agendado; só é bloqueado quando o evento ainda é rascunho (usuário, 04/12/2026).
- As duas vendas podem estar abertas ao mesmo tempo, só uma ou nenhuma. O sistema não obriga os kits a abrirem antes dos ingressos.
- A **compra de ingressos com cupom de kit** segue a janela da venda de ingressos: é a mesma tela de compra. Com ela fechada, o link do cupom mostra quando a venda de ingressos abre (se houver data) ou "A venda de ingressos ainda não foi aberta". O titular do kit compra junto com o público.
- Cada página mostra o estado da sua venda: a venda de kits (`/VendaKit/`), "Kits à venda" ou o motivo; a página do evento, "Ingressos a partir de dd/mm/aaaa hh:mm" ou "Vendas encerradas" (desde 30/12/2026 o kit não aparece na página do evento, [HU-197](HU-197-vitrine-de-kits.md)). Com as duas vendas fechadas, a página do evento mostra "Vendas em breve". Evento sem data e local não tem página de evento (usuário, 30/12/2026): com kits, o link leva à vitrine de kits; sem kits, não aparece.
- Kits vendidos continuam válidos quando a venda de kits fecha. Fechar a venda de kits não fecha a compra com cupom.
- Quando a venda de ingressos abre pela primeira vez, cada titular de kit com usos restantes recebe um e-mail com os códigos Disponíveis, os usos restantes e o link de compra com o cupom aplicado ([HU-164](HU-164-cupons-do-kit.md), aviso de 09/12/2026; alinhado em 30/12/2026, antes dizia "link de Meus kits").
- Cada abertura e cada fechamento, manual ou automático, fica registrado na auditoria ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)) com quem fez e a hora.
- Qualquer pessoa com o link compra o kit; não há validação de matrícula de aluno.
- O painel do evento (E01) mostra três cartões separados: **Página do evento** (publicada, data e link), **Venda de kits** e **Venda de ingressos** (aberta/fechada, modo, datas e botão Abrir/Fechar venda). O estado não depende só de cor: cada cartão tem o selo **Agendada**, **Aberta** ou **Fechada** e uma linha em texto com a data (ex.: "Fechada · abre em 10/11/2026 10:00 (agendada)"). Agendada = fechada agora e abre sozinha na data. O botão "Abrir só a venda de kits" abre os kits sem mexer nos ingressos.
- Quando uma venda não pode abrir, o cartão mostra "Não pode abrir: …" com o motivo (ex.: "conta de recebimento não testada", "nenhum ingresso cadastrado", "Kit Expressar 2026 com desconto a definir"), o link para corrigir e o botão de abrir desativado.
- Abrir a venda de kits exige ao menos 1 kit e a conta de recebimento testada; abrir a venda de ingressos exige local e ao menos 1 sessão com a capacidade do evento ("Não pode abrir: data e local a definir"), ao menos 1 imagem do evento, ao menos 1 ingresso ativo, nenhum kit com desconto a definir ([HU-162](HU-162-desconto-a-definir.md)) e, se houver ingresso pago, a conta de recebimento ([HU-012](../EP02-gestao-de-eventos/HU-012-publicar-evento.md)). Na data agendada, se faltar algum requisito, a venda não abre e o painel avisa o administrador; abre quando o requisito for resolvido (usuário, 04/12/2026).

```gherkin
Cenário: Fechar a venda de kits manualmente dentro do período agendado
  Dado a venda de kits por data de 20/09 a 20/10
  Quando o administrador clica em "Fechar venda" em 10/10
  Então a venda de kits deixa de vender os kits do evento
  E os cupons já vendidos continuam válidos
  E a auditoria registra o fechamento manual

Cenário: Cupom de kit antes de a venda de ingressos abrir
  Dado a venda de ingressos agendada para 10/11/2026 10:00
  E um cupom de kit de R$ 70,00 comprado em 25/09
  Quando o titular abre o link do cupom em 01/11
  Então a página informa "A venda de ingressos abre em 10/11/2026 10:00; use o cupom na tela de compra"
  E nenhuma compra é feita

Cenário: Vender kits com o evento só idealizado
  Dado o evento "Festival Expressar 2027" publicado sem sessões, sem local e sem ingresso
  E o Kit Expressar cadastrado e a conta de recebimento testada
  Quando o administrador clica em "Abrir venda" na venda de kits
  Então a venda de kits vende o kit e mostra "Data e local a definir"
  E o cartão da venda de ingressos mostra "Não pode abrir: data e local a definir"

Cenário: Abrir a venda de ingressos manualmente
  Dado a venda de ingressos no modo manual e fechada
  Quando o administrador clica em "Abrir venda"
  Então a compra de ingressos, com ou sem cupom de kit, fica disponível na hora
  E cada titular de kit com usos restantes recebe o e-mail "Venda de ingressos aberta", com os códigos, os usos restantes e o link de compra com o cupom
```
