# Estimativa de esforço — Django, Odoo e APEX

Este arquivo tem duas partes:

1. [Estimativa atual](#estimativa-atual--revisão-de-09122026): revisão de 09/12/2026 com o escopo atual do MVP. É a que vale para o planejamento.
2. [Histórico](#histórico--estimativa-original-03122026): a estimativa original de 03/12/2026, usada para escolher a stack. Não é apagada.

## Estimativa atual — revisão de 09/12/2026

Revisão de 09/12/2026, feita a partir da documentação completa da Release 1: as [75 HUs do MVP](roadmap.md#release-1--mvp-vender-e-validar-ingressos), o [modelo de dados](modelo-de-dados/README.md), a [UML](uml/README.md), os [requisitos não funcionais](requisitos-nao-funcionais.md), a [arquitetura](arquitetura.md) e o protótipo navegável. A arquitetura aprovada continua sendo Django; Odoo e APEX aparecem para comparação, com o mesmo escopo. A estimativa original, usada na escolha da stack, está mais abaixo em [Histórico](#histórico--estimativa-original-03122026).

### Premissas

- Unidade: **dias de trabalho de 1 desenvolvedor sênior** que já domina a tecnologia (dia ideal, sem reuniões longas). Cerca de 18 dias produtivos por mês.
- **Odoo:** supõe alguém que já domina Odoo 20; sem essa experiência, somar a curva de aprendizado (linha própria). Leitura de QR no credenciamento e geração de cupons na versão Community ainda precisam ser confirmadas.
- **APEX:** supõe Oracle Database Free ou Always Free (confirmar os termos) e o pacote PL/SQL de exemplo da Cobranca-API.
- Escopo: só as HUs da Release 1 no [roadmap](roadmap.md). Ficam fora: mapa e lugares marcados, lotes, cota PCD, boleto, transferência de ingresso, portaria offline, busca e filtros da vitrine, anonimização.
- Já feito no planejamento: protótipo das telas, modelo de dados com modelos Django, constraints e 12 testes no PostgreSQL, e os diagramas UML. Em Django o código é reaproveitado; em Odoo e APEX, só o desenho.
- A Cobranca-API já existe. Fica de fora a rota de **estorno de cartão**, que ainda falta nela (ver "Itens à parte").
- Fora do desenvolvimento: design visual, validação jurídica (prazo de guarda dos dados), convênio com o banco e hospedagem.

### Estimativa por épico (dias)

| Épico / bloco | HUs do MVP | Django | Odoo 20 | APEX | Por que a diferença |
|---|---:|---:|---:|---:|---|
| Base: projeto, ambientes, CI, deploy, worker, monitoramento e backup | — | 6 | 6 | 5 | APEX já traz servidor de páginas e agendador (DBMS_SCHEDULER) |
| EP01 Contas e permissões | 6 | 7 | 4 | 4,5 | APEX e Odoo já trazem login, perfis e convites; a conta de recebimento com certificado e juros do cartão é própria nas três |
| EP02 Eventos e assistente de criação | 14 | 11 | 7 | 8 | Odoo já tem eventos, sessões e modelos; o assistente em 4 etapas, a prévia e o checklist são próprios nas três |
| EP03 Local do evento | 1 | 1 | 0,5 | 0,5 | Só cadastro de locais (o mapa foi para a Release 3) |
| EP04 Ingressos, meia-entrada e cortesias | 3 | 4 | 4 | 3 | Odoo tem tipos de ingresso; a regra da meia e o máximo por sessão são próprios |
| EP05 Vitrine e página do evento | 2 | 3 | 2 | 4,5 | Odoo tem site de eventos pronto; página pública responsiva dá mais trabalho no APEX |
| EP06 Carrinho, checkout e pagamento | 7 | 12 | 14 | 11 | Reserva de 5 min com baixa atômica nas três; no Odoo, módulo de provedor de pagamento; no APEX, o pacote PL/SQL da Cobranca-API ajuda |
| EP07 Área do participante | 3 | 4 | 3 | 4 | Odoo tem portal do cliente |
| EP08 Check-in | 4 | 5 | 3,5 | 6 | Odoo tem leitura de QR no credenciamento (confirmar na Community); dois leitores ao mesmo tempo é regra própria |
| EP09 Financeiro | 3 | 5 | 5 | 3 | Relatórios e telas de conferência saem rápido no APEX |
| EP10 Cupons e comunicações | 6 | 6 | 4 | 5 | Odoo tem programas de desconto e e-mails agendados |
| EP11 Painéis | 2 | 2 | 1,5 | 1 | Gráficos e listas prontos no APEX |
| EP12 Regras de venda, auditoria e LGPD | 3 | 3 | 3 | 2,5 | Odoo tem histórico (chatter), mas a auditoria exigida é mais ampla |
| EP13 Confirmação, emissão e entrega | 3 | 5 | 3,5 | 5 | Odoo tem ingresso/crachá e fila de e-mail; o aviso assinado e idempotente é próprio nas três |
| EP14 Kits e cupons de kit | 11 | 14 | 14 | 12 | Regra própria nas três; no Odoo dá para partir da geração de cupons (confirmar) |
| EP15 Cadastros da administração | 7 | 8 | 6 | 5 | Formulários e grades de cadastro saem rápido no APEX e no Odoo |
| Testes automatizados | — | 8 | 9 | 8 | Gherkin, concorrência (estoque, cupom, check-in) e carga de 300 usuários; no Odoo os testes de concorrência são mais trabalhosos |
| Acessibilidade e celular | — | 3 | 4 | 4 | WCAG 2.1 AA: menos controle do HTML gerado no APEX e no Odoo |
| Homologação, ajustes e documentação | — | 8 | 8 | 8 | Piloto com o festival |
| Modelo de dados e UML já prontos | — | −3 | −1 | −1 | Em Django o código dos modelos é reaproveitado |
| **Total (quem domina a tecnologia)** | **75** | **112** | **101** | **99** | |
| Curva de aprendizado | | — | +15 a 20 | — | Só se a equipe não conhece Odoo |
| **Total ajustado** | | **112** | **116 a 121** | **99** | |

**Faixa provável (−15% a +30%), em dias:** Django 95 a 146 · Odoo 86 a 131 (com a curva de aprendizado, 99 a 157) · APEX 84 a 129. A faixa ficou mais estreita embaixo porque as regras estão detalhadas e o modelo de dados já foi testado no PostgreSQL.

As três ficam mais próximas do que na estimativa original: o mapa de assentos, que pesava mais no Odoo e no APEX, saiu do MVP, e o que sobrou de mais pesado (checkout, kits, confirmação de pagamento e testes de concorrência) é regra própria em qualquer tecnologia.

### Em prazo

| Equipe | Django | Odoo | APEX |
|---|---|---|---|
| 1 desenvolvedor | ~6,2 meses | ~5,6 meses (6,4 a 6,7 com a curva) | ~5,5 meses |
| 2 desenvolvedores | ~3,7 meses | ~3,4 meses (3,9 a 4,0 com a curva) | ~3,3 meses |

Com 2 pessoas o prazo não cai pela metade (fator de 0,6 sobre 1 pessoa): pedidos, pagamentos e kits dependem uns dos outros.

### Entregas na ordem da escola

A escola vende primeiro os kits (cerca de 90 dias antes do evento), depois os ingressos (30 a 40 dias antes) e por fim faz a portaria. O desenvolvimento segue a mesma ordem ([roadmap](roadmap.md)). Valores em Django; Odoo e APEX seguem a mesma proporção:

| Entrega | O que precisa estar pronto | Dias (acumulado) |
|---|---|---:|
| A. Venda de kits | Base, contas e conta de recebimento, cadastros, evento publicado, kits e cupons de kit, pagamento Pix e cartão, confirmação e emissão, auditoria | ~64 (64) |
| B. Venda de ingressos | Ingressos e meia, checkout com cupom de kit, cupons promocionais, meus ingressos, reembolsos, financeiro e painéis | ~33 (97) |
| C. Dia do evento | Check-in, teste de carga, acessibilidade, homologação | ~18 (115) |

O desconto de 3 dias do modelo pronto entra na entrega A. Na prática, a entrega A precisa estar no ar antes da abertura da venda de kits.

### O que mudou desde a estimativa original

| Mudança (Django) | Dias |
|---|---:|
| Estimativa original em Django | 118 |
| Mapa, assentos e cota PCD saíram do MVP (Release 3) | −17 |
| Lotes, portaria offline, busca na vitrine e transferência saíram do MVP | −4 |
| Cadastros da administração (EP15) entraram | +8 |
| Conta de recebimento com certificado, meios separados e juros do cartão | +3 |
| Assistente com rascunho, prévia, checklist e carrossel; adiar e cancelar | +4 |
| Kits: desconto a definir, janelas de venda, caixa e regerar cupom | +2 |
| Confirmação de pagamento consistente e pago após expirar | +2 |
| Requisitos não funcionais: carga, monitoramento, backup e acessibilidade | +5 |
| Testes de concorrência e carga | +2 |
| Ajustes menores em outros épicos | −8 |
| Modelo de dados e UML já prontos | −3 |
| **Estimativa revisada** | **112** |

| Total | Django | Odoo | APEX |
|---|---:|---:|---:|
| Estimativa original | 118 | 108 (123 a 128 com a curva) | 108 |
| Estimativa revisada | 112 | 101 (116 a 121 com a curva) | 99 |

### Custos fora do desenvolvimento

| | Django | Odoo | APEX |
|---|---|---|---|
| Licença | Nenhuma | Community: nenhuma. Enterprise: por usuário | Nenhuma (Oracle Database Free ou Always Free; confirmar os termos) |
| Atualização de versão | Baixa | Alta: módulos próprios precisam ser migrados a cada versão | Baixa (APEX atualiza bem) |
| Hospedagem | Servidor pequeno + PostgreSQL | Servidor pequeno + PostgreSQL | Oracle Cloud Always Free ou servidor próprio |
| Modelo de dados pronto | Reaproveitado (modelos Django) | Refazer em modelos Odoo | Refazer em tabelas Oracle |

### Itens à parte

| Item | Dias | Observação |
|---|---:|---|
| Estorno de cartão na Cobranca-API | 3 a 5 | Necessário para o arrependimento em 7 dias e o cancelamento do evento. Até existir, o reembolso de cartão é manual ("Fazer no banco") |
| Testes no sandbox do C6 | 1 a 2 | Parcelas fixas com `juros_por=loja` em 1x e N > 1 |
| Ambiente de produção | Eu não sei | Depende da hospedagem escolhida para a aplicação e a Cobranca-API |

### Riscos que mexem no número

1. **Convênio e certificado do banco:** sem acesso ao sandbox do C6 cedo, a entrega A atrasa.
2. **Juros do cartão:** se o teste de `parcelas_fixas` falhar, o cálculo do acréscimo muda.
3. **E-mail:** domínio com SPF, DKIM e DMARC precisa estar pronto antes da venda de kits.
4. **Prazo de guarda (jurídico):** pode exigir rotina de retenção.
5. **Experiência da equipe:** sem experiência em Django e HTMX, ou em APEX, somar a curva de aprendizado (no Odoo ela já está na tabela).
6. **Odoo 20 Community:** se não tiver leitura de QR no credenciamento ou geração de cupons de uso único, somar cerca de 3 a 5 dias.

## Histórico — estimativa original (03/12/2026)

Estimativa **inicial, por analogia**, do MVP, preparada em 03/12/2026 para comparar as três tecnologias e escolher a stack. Mantida como estava, só com as colunas na ordem Django, Odoo e APEX. O escopo dela ainda tinha mapa com assentos numerados e cota PCD, e não tinha os Cadastros da administração (EP15).

### Premissas

- Unidade: **dias de trabalho de 1 desenvolvedor sênior** que já domina a tecnologia (dia ideal, sem reuniões longas).
- **Odoo:** a coluna supõe alguém que já domina Odoo; se a equipe não tem essa experiência, somar a curva de aprendizado (linha própria).
- Ficam de fora: design visual (o protótipo já existe), validação jurídica, convênio com bancos e a rota de **estorno de cartão** que falta na Cobranca-API (estimada à parte).
- Mesmo escopo nas três: mapa com área livre e assentos numerados, cota PCD do evento, cadastro livre de kits que suporte as 6 configurações de exemplo, Pix e cartão pela Cobranca-API, check-in no celular.

### Estimativa por épico (dias)

| Épico / bloco | Django | Odoo 20 | APEX | Por que a diferença |
|---|---:|---:|---:|---|
| Base: projeto, ambientes, CI, deploy | 5 | 5 | 4 | |
| EP01 Contas e permissões | 4 | 1,5 | 2 | APEX e Odoo já trazem login, perfis e convites |
| EP02 Eventos e assistente de criação | 10 | 6 | 7 | Odoo já tem eventos, estágios e modelos; o assistente é próprio nas três |
| EP03 Mapa do local, assentos e cota PCD | 18 | 22 | 20 | Componente próprio nas três; mais trabalhoso de encaixar no APEX e no Odoo (OWL) |
| EP04 Ingressos, lotes e meia-entrada | 5 | 5 | 4 | Odoo tem tipos de ingresso; lote e meia são próprios |
| EP05 Vitrine e página do evento | 5 | 3 | 7 | Odoo tem site de eventos pronto; página pública no APEX dá mais trabalho |
| EP06 Checkout + Cobranca-API (Pix, cartão, aviso de pagamento) | 12 | 14 | 11 | No Odoo é preciso um módulo de provedor de pagamento; no APEX, o pacote PL/SQL de exemplo da Cobranca-API ajuda |
| EP07 Área do participante | 4 | 3 | 4 | |
| EP08 Check-in no celular | 7 | 4 | 8 | Odoo tem leitura de QR no credenciamento (confirmar se está na versão Community) |
| EP09 Financeiro, reembolso e conciliação | 5 | 5 | 3 | Relatórios e telas de conferência saem rápido no APEX |
| EP10 Cupons | 5 | 3 | 4 | Odoo tem programas de desconto e cupons |
| EP11 Relatórios | 3 | 2 | 1,5 | |
| EP12 Configuração, auditoria e LGPD | 4 | 4 | 3 | |
| EP13 Emissão do ingresso (QR, PDF, e-mail) | 5 | 3 | 5 | Odoo tem crachá/ingresso e e-mails agendados |
| EP14 Kits e cupons individuais | 12 | 12 | 10 | Regra própria nas três; no Odoo dá para partir da geração de cupons (confirmar) |
| Testes automatizados (cenários Gherkin, concorrência) | 6 | 7 | 6 | |
| Homologação, ajustes e documentação | 8 | 8 | 8 | |
| **Total (quem domina a tecnologia)** | **118** | **108** | **108** | |
| Curva de aprendizado | — | +15 a 20 | — | Só se a equipe não conhece Odoo |
| **Total ajustado** | **118** | **123 a 128** | **108** | |

**Faixa provável (−20% a +30%), em dias:** Django 95 a 155 · Odoo 100 a 165 · APEX 85 a 140.

### Em prazo

Considerando cerca de 18 dias produtivos por mês:

| Equipe | Django | Odoo | APEX |
|---|---|---|---|
| 1 desenvolvedor | ~6,5 meses | ~7 meses | ~6 meses |
| 2 desenvolvedores | ~4 meses | ~4,5 meses | ~3,5 meses |

Com 2 pessoas o prazo não cai pela metade: mapa, checkout e kits dependem um do outro.

### Estimativa de referência para o plano aprovado

O planejamento usa a coluna **Django**. A estimativa-base desta planilha de esforço permanece em **118 dias**, com faixa de **95 a 155 dias** conforme as premissas acima. APEX e Odoo ficam na tabela como comparação histórica de alternativas. A aprovação da stack não altera a estimativa nem inclui uma etapa de migração.

### Custos fora do desenvolvimento

| | Django | Odoo | APEX |
|---|---|---|---|
| Licença | Nenhuma | Community: nenhuma. Enterprise: por usuário | Nenhuma (Oracle Database Free ou Always Free; confirmar os termos) |
| Atualização de versão | Baixa | Alta: módulos próprios precisam ser migrados a cada versão | Baixa (APEX atualiza bem) |
| Hospedagem | Servidor pequeno + PostgreSQL | Servidor pequeno + PostgreSQL | Oracle Cloud Always Free ou servidor próprio |

### Itens à parte

| Item | Dias | Observação |
|---|---:|---|
| Estorno de cartão na Cobranca-API | 3 a 5 | Necessário para vender com cartão (arrependimento e cancelamento) |
| MVP enxuto para 400 pessoas | −12 a −15 | Começar só com área livre (sem assento numerado) e check-in online |

### O que precisa ser confirmado

1. Experiência real da equipe em cada tecnologia (muda muito o Odoo e um pouco o Django).
2. No Odoo 20 Community: leitura de QR no credenciamento e geração de cupons de uso único.
3. Se o MVP precisa mesmo de assentos numerados e do cadastro de kits completo (todas as opções de desconto e validade) no primeiro evento.
