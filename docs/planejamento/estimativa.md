# Estimativa de esforço — Django, APEX e Odoo

Estimativa **inicial, por analogia**, do MVP (Release 1 do [roadmap](roadmap.md): 71 HUs em 14 épicos), para comparar as três tecnologias. Ainda não foi validada com quem vai desenvolver; serve para decidir, não para fechar prazo.

## Premissas

- Unidade: **dias de trabalho de 1 desenvolvedor sênior** que já domina a tecnologia (dia ideal, sem reuniões longas).
- **Odoo:** a coluna supõe alguém que já domina Odoo; se a equipe não tem essa experiência, somar a curva de aprendizado (linha própria).
- Ficam de fora: design visual (o protótipo já existe), validação jurídica, convênio com bancos e a rota de **estorno de cartão** que falta na Cobranca-API (estimada à parte).
- Mesmo escopo nas três: mapa com área livre e assentos numerados, cota PCD do evento, cadastro livre de kits que suporte as 6 configurações de exemplo, Pix e cartão pela Cobranca-API, check-in no celular.

## Estimativa por épico (dias)

| Épico / bloco | Django | APEX | Odoo 20 | Por que a diferença |
|---|---:|---:|---:|---|
| Base: projeto, ambientes, CI, deploy | 5 | 4 | 5 | |
| EP01 Contas e permissões | 4 | 2 | 1,5 | APEX e Odoo já trazem login, perfis e convites |
| EP02 Eventos e assistente de criação | 10 | 7 | 6 | Odoo já tem eventos, estágios e modelos; o assistente é próprio nas três |
| EP03 Mapa do local, assentos e cota PCD | 18 | 20 | 22 | Componente próprio nas três; mais trabalhoso de encaixar no APEX e no Odoo (OWL) |
| EP04 Ingressos, lotes e meia-entrada | 5 | 4 | 5 | Odoo tem tipos de ingresso; lote e meia são próprios |
| EP05 Vitrine e página do evento | 5 | 7 | 3 | Odoo tem site de eventos pronto; página pública no APEX dá mais trabalho |
| EP06 Checkout + Cobranca-API (Pix, cartão, aviso de pagamento) | 12 | 11 | 14 | No Odoo é preciso um módulo de provedor de pagamento; no APEX, o pacote PL/SQL de exemplo da Cobranca-API ajuda |
| EP07 Área do participante | 4 | 4 | 3 | |
| EP08 Check-in no celular | 7 | 8 | 4 | Odoo tem leitura de QR no credenciamento (confirmar se está na versão Community) |
| EP09 Financeiro, reembolso e conciliação | 5 | 3 | 5 | Relatórios e telas de conferência saem rápido no APEX |
| EP10 Cupons | 5 | 4 | 3 | Odoo tem programas de desconto e cupons |
| EP11 Relatórios | 3 | 1,5 | 2 | |
| EP12 Configuração, auditoria e LGPD | 4 | 3 | 4 | |
| EP13 Emissão do ingresso (QR, PDF, e-mail) | 5 | 5 | 3 | Odoo tem crachá/ingresso e e-mails agendados |
| EP14 Kits e cupons individuais | 12 | 10 | 12 | Regra própria nas três; no Odoo dá para partir da geração de cupons (confirmar) |
| Testes automatizados (cenários Gherkin, concorrência) | 6 | 6 | 7 | |
| Homologação, ajustes e documentação | 8 | 8 | 8 | |
| **Total (quem domina a tecnologia)** | **118** | **108** | **108** | |
| Curva de aprendizado | — | — | +15 a 20 | Só se a equipe não conhece Odoo |
| **Total ajustado** | **118** | **108** | **123 a 128** | |

**Faixa provável (−20% a +30%), em dias:** Django 95 a 155 · APEX 85 a 140 · Odoo 100 a 165.

## Em prazo

Considerando cerca de 18 dias produtivos por mês:

| Equipe | Django | APEX | Odoo |
|---|---|---|---|
| 1 desenvolvedor | ~6,5 meses | ~6 meses | ~7 meses |
| 2 desenvolvedores | ~4 meses | ~3,5 meses | ~4,5 meses |

Com 2 pessoas o prazo não cai pela metade: mapa, checkout e kits dependem um do outro.

## Plano decidido: Django e depois APEX

A migração reaproveita boa parte do trabalho, mas não é de graça:

| Item | Dias |
|---|---:|
| Fase 1 — Django completo | 118 |
| Fase 2 — APEX completo | 108 |
| (−) Reaproveitado: componente do mapa, PWA de check-in, cenários de teste, contrato da API | −20 |
| (+) Migração de dados, ensaio e virada | +8 |
| **Fase 2 — migração para APEX** | **~96** |
| **Total das duas fases** | **~214** |

Ir direto para APEX custaria ~108 dias. **Django primeiro e depois APEX custa cerca de duas vezes isso**: o ganho é ter o produto em Django (aberto, sem Oracle) e depois o mesmo produto em APEX como vitrine.

## Custos fora do desenvolvimento

| | Django | APEX | Odoo |
|---|---|---|---|
| Licença | Nenhuma | Nenhuma (Oracle Database Free ou Always Free; confirmar os termos) | Community: nenhuma. Enterprise: por usuário |
| Atualização de versão | Baixa | Baixa (APEX atualiza bem) | Alta: módulos próprios precisam ser migrados a cada versão |
| Hospedagem | Servidor pequeno + PostgreSQL | Oracle Cloud Always Free ou servidor próprio | Servidor pequeno + PostgreSQL |

## Itens à parte

| Item | Dias | Observação |
|---|---:|---|
| Estorno de cartão na Cobranca-API | 3 a 5 | Necessário para vender com cartão (arrependimento e cancelamento) |
| MVP enxuto para 400 pessoas | −12 a −15 | Começar só com área livre (sem assento numerado) e check-in online |

## O que precisa ser confirmado

1. Experiência real da equipe em cada tecnologia (muda muito o Odoo e um pouco o Django).
2. No Odoo 20 Community: leitura de QR no credenciamento e geração de cupons de uso único.
3. Se o MVP precisa mesmo de assentos numerados e do cadastro de kits completo (todas as opções de desconto e validade) no primeiro evento.
