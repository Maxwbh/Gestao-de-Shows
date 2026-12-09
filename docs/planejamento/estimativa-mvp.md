# Estimativa revisada do MVP — Django, Odoo e APEX

Revisão de 09/12/2026, feita a partir da documentação completa da Release 1: as [75 HUs do MVP](roadmap.md#release-1--mvp-vender-e-validar-ingressos), o [modelo de dados](modelo-de-dados/README.md), a [UML](uml/README.md), os [requisitos não funcionais](requisitos-nao-funcionais.md), a [arquitetura](arquitetura.md) e o protótipo navegável. A [estimativa original](estimativa.md) fica como registro da escolha da stack. A arquitetura aprovada continua sendo Django; Odoo e APEX aparecem para comparação, com o mesmo escopo.

## Premissas

- Unidade: **dias de trabalho de 1 desenvolvedor sênior** que já domina a tecnologia (dia ideal, sem reuniões longas). Cerca de 18 dias produtivos por mês.
- **Odoo:** supõe alguém que já domina Odoo 20; sem essa experiência, somar a curva de aprendizado (linha própria). Leitura de QR no credenciamento e geração de cupons na versão Community ainda precisam ser confirmadas.
- **APEX:** supõe Oracle Database Free ou Always Free (confirmar os termos) e o pacote PL/SQL de exemplo da Cobranca-API.
- Escopo: só as HUs da Release 1 no [roadmap](roadmap.md). Ficam fora: mapa e lugares marcados, lotes, cota PCD, boleto, transferência de ingresso, portaria offline, busca e filtros da vitrine, anonimização.
- Já feito no planejamento: protótipo das telas, modelo de dados com modelos Django, constraints e 12 testes no PostgreSQL, e os diagramas UML. Em Django o código é reaproveitado; em Odoo e APEX, só o desenho.
- A Cobranca-API já existe. Fica de fora a rota de **estorno de cartão**, que ainda falta nela (ver "Itens à parte").
- Fora do desenvolvimento: design visual, validação jurídica (prazo de guarda dos dados), convênio com o banco e hospedagem.

## Estimativa por épico (dias)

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

## Em prazo

| Equipe | Django | Odoo | APEX |
|---|---|---|---|
| 1 desenvolvedor | ~6,2 meses | ~5,6 meses (6,4 a 6,7 com a curva) | ~5,5 meses |
| 2 desenvolvedores | ~3,7 meses | ~3,4 meses (3,9 a 4,0 com a curva) | ~3,3 meses |

Com 2 pessoas o prazo não cai pela metade (fator de 0,6 sobre 1 pessoa): pedidos, pagamentos e kits dependem uns dos outros.

## Entregas na ordem da escola

A escola vende primeiro os kits (cerca de 90 dias antes do evento), depois os ingressos (30 a 40 dias antes) e por fim faz a portaria. O desenvolvimento segue a mesma ordem ([roadmap](roadmap.md)). Valores em Django; Odoo e APEX seguem a mesma proporção:

| Entrega | O que precisa estar pronto | Dias (acumulado) |
|---|---|---:|
| A. Venda de kits | Base, contas e conta de recebimento, cadastros, evento publicado, kits e cupons de kit, pagamento Pix e cartão, confirmação e emissão, auditoria | ~64 (64) |
| B. Venda de ingressos | Ingressos e meia, checkout com cupom de kit, cupons promocionais, meus ingressos, reembolsos, financeiro e painéis | ~33 (97) |
| C. Dia do evento | Check-in, teste de carga, acessibilidade, homologação | ~18 (115) |

O desconto de 3 dias do modelo pronto entra na entrega A. Na prática, a entrega A precisa estar no ar antes da abertura da venda de kits.

## O que mudou desde a estimativa original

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

## Custos fora do desenvolvimento

| | Django | Odoo | APEX |
|---|---|---|---|
| Licença | Nenhuma | Community: nenhuma. Enterprise: por usuário | Nenhuma (Oracle Database Free ou Always Free; confirmar os termos) |
| Atualização de versão | Baixa | Alta: módulos próprios precisam ser migrados a cada versão | Baixa (APEX atualiza bem) |
| Hospedagem | Servidor pequeno + PostgreSQL | Servidor pequeno + PostgreSQL | Oracle Cloud Always Free ou servidor próprio |
| Modelo de dados pronto | Reaproveitado (modelos Django) | Refazer em modelos Odoo | Refazer em tabelas Oracle |

## Itens à parte

| Item | Dias | Observação |
|---|---:|---|
| Estorno de cartão na Cobranca-API | 3 a 5 | Necessário para o arrependimento em 7 dias e o cancelamento do evento. Até existir, o reembolso de cartão é manual ("Fazer no banco") |
| Testes no sandbox do C6 | 1 a 2 | Parcelas fixas com `juros_por=loja` em 1x e N > 1 |
| Ambiente de produção | Eu não sei | Depende da hospedagem escolhida para a aplicação e a Cobranca-API |

## Riscos que mexem no número

1. **Convênio e certificado do banco:** sem acesso ao sandbox do C6 cedo, a entrega A atrasa.
2. **Juros do cartão:** se o teste de `parcelas_fixas` falhar, o cálculo do acréscimo muda.
3. **E-mail:** domínio com SPF, DKIM e DMARC precisa estar pronto antes da venda de kits.
4. **Prazo de guarda (jurídico):** pode exigir rotina de retenção.
5. **Experiência da equipe:** sem experiência em Django e HTMX, ou em APEX, somar a curva de aprendizado (no Odoo ela já está na tabela).
6. **Odoo 20 Community:** se não tiver leitura de QR no credenciamento ou geração de cupons de uso único, somar cerca de 3 a 5 dias.
