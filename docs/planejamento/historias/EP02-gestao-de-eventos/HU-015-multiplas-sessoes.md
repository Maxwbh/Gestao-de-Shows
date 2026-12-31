# HU-015 — Múltiplas sessões · M · SY/OD

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** cadastrar várias sessões (datas/horários) para o mesmo evento, **para** vender uma turnê ou temporada em uma única página.

> Promovida a **M** em 03/12/2026: o festival da Expressar tem duas sessões (19 e 20/12/2026).

<!-- telas -->
**Tela no protótipo:** T03 Assistente ⓶ Data e local

<a href="../../../imagens/prototipo/T03-erro.png"><img src="../../../imagens/prototipo/T03-erro.png" alt="T03 · Capacidade do evento acima da capacidade do local" width="720"></a>

<a href="../../../imagens/prototipo/T03-definir-depois.png"><img src="../../../imagens/prototipo/T03-definir-depois.png" alt="T03 · Data e local com Definir depois (evento só idealizado)" width="720"></a>

<a href="../../../imagens/prototipo/T03-usos-de-cupons.png"><img src="../../../imagens/prototipo/T03-usos-de-cupons.png" alt="T03 · Usos de cupons disponíveis ao cadastrar as sessões" width="720"></a>

<a href="../../../imagens/prototipo/S05-data-local.png"><img src="../../../imagens/prototipo/S05-data-local.png" alt="S05 · E-mail "Data e local definidos" aos titulares de kit" width="720"></a>
<!-- /telas -->

<!-- app -->
**Na aplicação** (09/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): Etapa 2 Data e local: várias sessões com Adicionar, Duplicar e Remover, local por sessão, capacidade do evento em cada local e avisos de mudança depois de vendas. Os cenários Gherkin viraram testes. Desde 18/12/2026 (revisão de UX, 4ª rodada): a sessão salva vira uma linha ("19/12/2030 16:30 · UNIFEMM — Auditório principal · vende até 520 lugares · Editar"), e o bloco **Locais deste evento** separa a **capacidade máxima do local** (do cadastro) do **limite de venda deste evento**, editável ao lado de cada local; abaixo do limite, "Vale para as N sessões neste local: …" mostra as sessões afetadas. Em 11/12/2026: evento só idealizado na venda dos kits, com `Definir depois`, "Usos de cupons disponíveis" (e os cupons sem limite à parte) comparados com a capacidade total das sessões, e o e-mail "Data e local definidos" a cada titular de kit, uma vez, quando a 1ª sessão é cadastrada com o evento publicado. Em 17/12/2026 (revisão de UX de T03): cada sessão começa por data, horário e local numa linha, com "Vende até N lugares · `Alterar limite`"; término e abertura dos portões em `Mais opções`; o limite do evento em cada local fica recolhido e abre quando foi alterado ou tem erro.

<a href="../../../imagens/aplicacao/APP-04-data-e-local.png"><img src="../../../imagens/aplicacao/APP-04-data-e-local.png" alt="Etapa Data e local" width="720"></a>
<a href="../../../imagens/aplicacao/APP-05-data-e-local-erros.png"><img src="../../../imagens/aplicacao/APP-05-data-e-local-erros.png" alt="Etapa Data e local com erros" width="720"></a>
<a href="../../../imagens/aplicacao/APP-34-definir-depois.png"><img src="../../../imagens/aplicacao/APP-34-definir-depois.png" alt="Etapa Data e local com Definir depois" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- **Sessões depois da venda dos kits** (usuário, 10/12/2026): o evento pode existir, ser publicado e vender kits **sem nenhuma sessão**. A escola usa a venda dos kits para escolher o local e a data que comportam o público esperado; só então cadastra as sessões. A venda de ingressos exige ao menos 1 sessão com local e capacidade do evento.
- **Usos de cupons disponíveis ao escolher o local** (usuário, 10/12/2026): na etapa Data e local, quando o evento tem kits vendidos, a tela mostra "Usos de cupons disponíveis: N" (soma dos usos restantes dos cupons de usos limitados; os ilimitados aparecem à parte, sem número) como referência para estimar o público, junto com a estimativa de público avulso que a escola considerar. Ao informar a capacidade do evento, compara: "Capacidade total das sessões: 1.040 · usos de cupons disponíveis: 1.230". É só informação; não bloqueia o cadastro ([HU-182](../EP14-kits-de-ingressos-e-cupons-de-kit/HU-182-caixa-antecipado-dos-kits.md)).
- **Primeira definição de data e local** (usuário, 10/12/2026): cadastrar as primeiras sessões de um evento publicado não é adiamento ([HU-017](HU-017-adiar-evento.md)). A página troca "Data e local a definir" pelas sessões, e cada titular de kit recebe o e-mail "Data e local definidos" com as sessões e a data de abertura da venda de ingressos, se houver.
- **Cada sessão muda data, hora e local; o resto é igual** (usuário, 04/12/2026; local por sessão em 09/12/2026): ingresso, preços e Meia são do evento e valem para todas as sessões. O mesmo evento pode ter sessões em locais diferentes.
- **Capacidade em dois níveis** (usuário, 09/12/2026):
  1. O **local** tem a capacidade máxima (ex.: UNIFEMM, 600 pessoas), cadastrada em Locais ([HU-020](../EP03-local-do-evento/HU-020-cadastro-de-locais.md)).
  2. O **evento naquele local** tem a capacidade do evento (ex.: 520 pessoas), que não pode passar da capacidade máxima do local. Ela vale igual para todas as sessões do evento nesse local, mesmo em datas diferentes; cada sessão tem estoque próprio.
- Cada sessão pertence ao par **evento + local** (usuário, 09/12/2026): não existe sessão sem a capacidade do evento no seu local. Cada sessão vende até a capacidade do evento no seu local. Se o mesmo evento tiver sessões em outro local, ali vale a capacidade do evento naquele local (ex.: 100 na Sede, de no máximo 120).
- **Limites combinados** (referência: Odoo 20, "Múltiplos horários"): a capacidade da sessão é o limite geral; o máximo de Meias ([HU-032](../EP04-ingressos/HU-032-meia-entrada.md)) vale dentro dele. A venda para no primeiro limite atingido. O máximo de Meias não reserva lugares para a Meia.
- O comprador escolhe primeiro a sessão, com a disponibilidade de cada uma, e depois Inteira ou Meia (como no Odoo).
- No assistente (T03), cada sessão tem **data\***, **horário de início\***, **local\*** (padrão: o local da sessão anterior), horário de término (opcional) e abertura dos portões (opcional). Para cada local usado pelas sessões, o assistente pede a **capacidade do evento neste local\*** (padrão: a capacidade máxima do local), com o limite do local ao lado ("máx. 600"). Botões: `+ Adicionar sessão`, `Duplicar` e `Remover` (some quando há uma só sessão).
- Validação no campo: a data precisa estar no futuro e não pode haver duas sessões com a mesma data e horário de início.
- Sessão sem local: o campo fica vermelho com "Escolha o local da sessão" e o checklist ([HU-143](HU-143-checklist-de-publicacao.md)) aponta o campo.
- Capacidade do evento acima da do local: o campo fica vermelho com "Capacidade 650 acima do limite do local (600 lugares no UNIFEMM). Reduza para até 600." e o checklist aponta o campo.
```gherkin
Esquema do Cenário: Sessões do evento no assistente
  Dado o local "UNIFEMM — Auditório principal" com capacidade máxima de 600
  E o local "Sede da Expressar — Sala de espetáculos" com capacidade máxima de 120
  E o evento com capacidade de 520 no UNIFEMM e de 100 na Sede
  E a Sessão 1 em 19/12/2026 16:30 no UNIFEMM
  Quando cadastro a sessão de "<data>" às "<inicio>" no local "<local>"
  Então vejo "<resultado>"

  Exemplos:
    | data       | inicio | local   | resultado                              |
    | 20/12/2026 | 16:30  | UNIFEMM | sessão válida, vende até 520           |
    | 21/12/2026 | 20:00  | Sede    | sessão válida, vende até 100           |
    | 19/12/2026 | 16:30  | UNIFEMM | erro: mesma data e horário da Sessão 1 |
    | 22/12/2026 | 20:00  |         | erro: escolha o local da sessão        |

Cenário: Evento idealizado recebe as sessões depois da venda dos kits
  Dado o evento "Festival Expressar 2027" publicado sem sessões, com a página "Data e local a definir"
  E 82 kits Expressar vendidos, com 1.230 usos restantes nos cupons
  Quando o administrador cadastra as sessões de 18 e 19/12/2027 no UNIFEMM, com capacidade do evento de 520
  Então a tela mostra "Capacidade total das sessões: 1.040 · usos de cupons disponíveis: 1.230"
  E a página do evento passa a mostrar as duas sessões
  E cada titular de kit recebe o e-mail "Data e local definidos"

Cenário: Capacidade do evento acima da capacidade do local
  Dado o local "UNIFEMM — Auditório principal" com capacidade máxima de 600
  Quando informo 650 como capacidade do evento no UNIFEMM
  Então vejo "Capacidade 650 acima do limite do local (600 lugares no UNIFEMM). Reduza para até 600."
```
- Cada sessão tem o mesmo ingresso do espetáculo (Inteira e Meia, em qualquer lugar) e vende até a capacidade do evento no seu local (ex.: 520 no UNIFEMM, 100 na Sede); vender numa sessão não afeta a outra.
- O kit é **do evento** (decisão da Expressar, 03/12/2026): o cupom vale para qualquer sessão, e o comprador escolhe a sessão na tela de compra, onde inclui o cupom.
- Não há reserva de lugares para kits. O painel informa quando os cupons ainda não usados passam da capacidade livre de uma das sessões, só como informação.
- **Alterações depois de vendas (usuário, 04/12/2026):** trocar o local ou mudar a data de uma sessão com vendas mostra um aviso ao salvar; reduzir a capacidade do evento num local com sessões vendidas também. Se a nova capacidade for menor que os ingressos já comprados na sessão, o aviso é **importante** (em destaque) e diz quantos ingressos excedem. O sistema não remaneja nem reembolsa sozinho: o administrador trata fora do sistema.
```gherkin
Cenário: Reduzir a capacidade abaixo dos ingressos comprados
  Dado a sessão de 19/12/2026 no UNIFEMM, com capacidade do evento de 520 e 412 ingressos comprados
  Quando o administrador muda a capacidade do evento no UNIFEMM para 400 e salva
  Então a tela mostra o aviso importante "12 ingressos já comprados excedem a nova capacidade"
  E nenhum ingresso é remanejado ou reembolsado pelo sistema
```
