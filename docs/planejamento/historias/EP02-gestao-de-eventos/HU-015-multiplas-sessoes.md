# HU-015 — Múltiplas sessões · M · SY/OD

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** cadastrar várias sessões (datas/horários) para o mesmo evento, **para** vender uma turnê ou temporada em uma única página.

> Promovida a **M** em 03/12/2026: o festival da Expressar tem duas sessões (19 e 20/12/2026).

<!-- telas -->
**Tela no protótipo:** T03 Assistente ⓶ Data e local

<a href="../../../assets/telas/T03-erro.png"><img src="../../../assets/telas/T03-erro.png" alt="T03 · Sessão com data e horário repetidos; cada sessão com o seu local" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- **Cada sessão muda data, hora e local; o resto é igual** (usuário, 04/12/2026; local por sessão em 09/12/2026): ingresso, preços e Meia são do evento e valem para todas as sessões. O mesmo evento pode ter sessões em locais diferentes.
- **A capacidade existe só no local** (usuário, 09/12/2026): o evento e a sessão não guardam capacidade. Cada sessão vende até a capacidade do seu local (`Local.capacidade_maxima`), com estoque independente por sessão. Sessões no mesmo local têm a mesma capacidade, mesmo em datas diferentes.
- **Limites combinados** (referência: Odoo 20, "Múltiplos horários"): a capacidade da sessão é o limite geral; o máximo de Meias ([HU-032](../EP04-ingressos/HU-032-meia-entrada.md)) vale dentro dele. A venda para no primeiro limite atingido. O máximo de Meias não reserva lugares para a Meia.
- O comprador escolhe primeiro a sessão, com a disponibilidade de cada uma, e depois Inteira ou Meia (como no Odoo).
- No assistente (T03), cada sessão tem **data\***, **horário de início\***, **local\*** (padrão: o local da sessão anterior), horário de término (opcional) e abertura dos portões (opcional). A capacidade aparece ao lado do local, só para leitura ("600 lugares"); muda-se em Cadastros › Locais ([HU-020](../EP03-local-do-evento/HU-020-cadastro-de-locais.md)). Botões: `+ Adicionar sessão`, `Duplicar` e `Remover` (some quando há uma só sessão).
- Validação no campo: a data precisa estar no futuro e não pode haver duas sessões com a mesma data e horário de início.
- Sessão sem local: o campo fica vermelho com "Escolha o local da sessão" e o checklist ([HU-143](HU-143-checklist-de-publicacao.md)) aponta o campo.
```gherkin
Esquema do Cenário: Sessões do evento no assistente
  Dado o local "UNIFEMM — Auditório principal" com 600 lugares
  E o local "Sede da Expressar — Sala de espetáculos" com 120 lugares
  E a Sessão 1 em 19/12/2026 às 16:30 no UNIFEMM
  Quando cadastro a sessão de "<data>" às "<inicio>" no local "<local>"
  Então vejo "<resultado>"

  Exemplos:
    | data       | inicio | local   | resultado                              |
    | 20/12/2026 | 16:30  | UNIFEMM | sessão válida, vende até 600           |
    | 21/12/2026 | 20:00  | Sede    | sessão válida, vende até 120           |
    | 19/12/2026 | 16:30  | UNIFEMM | erro: mesma data e horário da Sessão 1 |
    | 22/12/2026 | 20:00  |         | erro: escolha o local da sessão        |
```
- Cada sessão tem o mesmo ingresso do espetáculo (Inteira e Meia, em qualquer lugar) e a capacidade do seu local (ex.: 600 no UNIFEMM, 120 na sede); vender numa sessão não afeta a outra.
- O kit é **do evento** (decisão da Expressar, 03/12/2026): o cupom vale para qualquer sessão, e o comprador escolhe a sessão na tela de compra, onde inclui o cupom.
- Não há reserva de lugares para kits. O painel informa quando os cupons ainda não usados passam da capacidade livre de uma das sessões, só como informação.
- **Alterações depois de vendas (usuário, 04/12/2026):** trocar o local ou mudar a data de uma sessão com vendas mostra um aviso ao salvar; reduzir a capacidade de um local com sessões vendidas também (Cadastros › Locais). Se a nova capacidade for menor que os ingressos já comprados na sessão, o aviso é **importante** (em destaque) e diz quantos ingressos excedem. O sistema não remaneja nem reembolsa sozinho: o administrador trata fora do sistema.
```gherkin
Cenário: Reduzir a capacidade abaixo dos ingressos comprados
  Dado a sessão de 19/12/2026 com 600 lugares e 412 ingressos comprados
  Quando o administrador troca o local da sessão por um de 400 lugares e salva
  Então a tela mostra o aviso importante "12 ingressos já comprados excedem a nova capacidade"
  E nenhum ingresso é remanejado ou reembolsado pelo sistema
```
