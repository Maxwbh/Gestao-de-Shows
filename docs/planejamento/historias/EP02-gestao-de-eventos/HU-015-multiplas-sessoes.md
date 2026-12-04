# HU-015 — Múltiplas sessões · M · SY/OD

[Índice das HUs](../README.md) · [EP02 — Gestão de Eventos](README.md)

**Como** produtor, **quero** cadastrar várias sessões (datas/horários) para o mesmo evento, **para** vender uma turnê ou temporada em uma única página.

> Promovida a **M** em 03/12/2026: o festival da Expressar tem duas sessões (19 e 20/12/2026).

<!-- telas -->
**Tela no protótipo:** T03 Assistente ⓶ Data e local

<a href="../../../assets/telas/T03-erro.png"><img src="../../../assets/telas/T03-erro.png" alt="T03 · Capacidade por sessão acima do local" width="720"></a>

<!-- /telas -->

**Critérios de aceite**
- **Cada sessão só muda data e hora; o resto é igual** (usuário, 04/12/2026): capacidade por sessão, ingresso, preços e Meia são do evento e valem para todas as sessões. O estoque é independente: cada sessão vende até a capacidade.
- **Limites combinados** (referência: Odoo 20, "Múltiplos horários"): a capacidade da sessão é o limite geral; o máximo de Meias ([HU-032](../EP04-ingressos/HU-032-meia-entrada.md)) vale dentro dele. A venda para no primeiro limite atingido. O máximo de Meias não reserva lugares para a Meia.
- O comprador escolhe primeiro a sessão, com a disponibilidade de cada uma, e depois Inteira ou Meia (como no Odoo).
- No assistente (T03), cada sessão tem **data\***, **horário de início\***, horário de término (opcional) e abertura dos portões (opcional). A **capacidade por sessão\*** é um campo único do evento (padrão: capacidade do local; não pode passar dela). Botões: `+ Adicionar sessão`, `Duplicar` e `Remover` (some quando há uma só sessão).
- Validação no campo: a data precisa estar no futuro e não pode haver duas sessões com a mesma data e horário de início.
- Capacidade acima da do local: o campo fica vermelho com "Capacidade X acima do limite do local (600 lugares em …). Reduza para até 600." e o checklist ([HU-143](HU-143-checklist-de-publicacao.md)) aponta o campo. Abaixo dele aparece "Limite do local: 600 lugares (usado como padrão)".
```gherkin
Esquema do Cenário: Sessões do evento no assistente
  Dado o local "UNIFEMM — Auditório principal" com 600 lugares
  Quando cadastro a sessão de "<data>" às "<inicio>" com capacidade "<capacidade>"
  Então vejo "<resultado>"

  Exemplos:
    | data       | inicio | capacidade | resultado                                   |
    | 19/12/2026 | 16:30  | 600        | sessão válida                               |
    | 20/12/2026 | 16:30  |            | sessão válida com 600 (capacidade do local) |
    | 19/12/2026 | 16:30  | 600        | erro: mesma data e horário da Sessão 1      |
    | 20/12/2026 | 20:00  | 700        | erro: capacidade maior que a do local (600) |
```
- Cada sessão tem o mesmo ingresso do espetáculo (Inteira e Meia, em qualquer lugar) e capacidade própria (ex.: 600 no UNIFEMM); vender numa sessão não afeta a outra.
- O kit é **do evento** (decisão da Expressar, 03/12/2026): o cupom vale para qualquer sessão, e o comprador escolhe a sessão na tela de compra, onde inclui o cupom.
- Não há reserva de lugares para kits. O painel informa quando os cupons ainda não usados passam da capacidade livre de uma das sessões, só como informação.
- **Alterações depois de vendas (usuário, 04/12/2026):** trocar o local, reduzir a capacidade ou mudar a data de uma sessão com vendas mostra um aviso ao salvar. Se a nova capacidade for menor que os ingressos já comprados na sessão, o aviso é **importante** (em destaque) e diz quantos ingressos excedem. O sistema não remaneja nem reembolsa sozinho: o administrador trata fora do sistema.
```gherkin
Cenário: Reduzir a capacidade abaixo dos ingressos comprados
  Dado a sessão de 19/12/2026 com 600 lugares e 412 ingressos comprados
  Quando o administrador muda a capacidade para 400 e salva
  Então a tela mostra o aviso importante "12 ingressos já comprados excedem a nova capacidade"
  E nenhum ingresso é remanejado ou reembolsado pelo sistema
```
