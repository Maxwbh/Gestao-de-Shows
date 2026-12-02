# Roadmap Sugerido

Proposta inicial de releases, para validação com o time e os stakeholders.

## Release 1 — MVP: vender e validar ingressos

Objetivo: um produtor consegue publicar um show, vender ingressos online e fazer o check-in.

| Épico | HUs |
|---|---|
| EP01 Contas e Permissões | HU-001, HU-002, HU-003, HU-004, HU-005 |
| EP02 Eventos | HU-010, HU-011, HU-012, HU-016, HU-017, HU-018, HU-140, HU-141, HU-142, HU-143, HU-144 |
| EP03 Local, Setores e Assentos | HU-020, HU-021, HU-022, HU-023, HU-029 |
| EP04 Ingressos | HU-030, HU-031, HU-032, HU-035 |
| EP05 Vitrine | HU-040, HU-041, HU-042 |
| EP06 Checkout | HU-050, HU-051, HU-052, HU-053, HU-054, HU-055, HU-056 |
| EP07 Participante | HU-060, HU-063, HU-066 |
| EP08 Check-in | HU-070, HU-071, HU-074 |
| EP09 Financeiro | HU-080, HU-081, HU-082 |
| EP10 Marketing | HU-090, HU-091, HU-130, HU-131, HU-132, HU-134, HU-135 |
| EP11 Relatórios | HU-100, HU-101 |
| EP12 Admin/LGPD | HU-110, HU-112, HU-113, HU-114 |
| EP13 Confirmação, emissão e entrega | HU-120, HU-121, HU-122 |

**Primeira entrega de ponta a ponta:** criar um show pelo assistente (HU-140), configurar um setor e um lote (HU-144), criar um cupom na revisão (HU-130) e publicar. Pelo link do evento, aplicar o cupom no checkout (HU-052), confirmar pedido gratuito ou pagamento Pix, emitir o QR Code e validar a entrada. Testar disputa pela última unidade, confirmação repetida e reprocessamento de entrega antes do piloto.

**Mapa de assentos no MVP:** eventos com lugar marcado usam o mapa no modelo sala de cinema (HU-022), a escolha de lugar pelo comprador (HU-023) e a cota legal de acessibilidade (HU-029). O editor visual de setores (HU-025 a HU-028) continua na Release 2. No MVP, o mapa é ligado a um setor do evento; eventos só de pista seguem sem mapa. Testar também a disputa pelo mesmo lugar e a liberação automática dos lugares reservados 24 h (ou 72 h) antes do evento.

## Release 2 — Operação profissional

HU-006, HU-025, HU-026, HU-027, HU-028, HU-145, HU-146, HU-147, HU-133, HU-136, HU-137, HU-013, HU-014, HU-015, HU-019, HU-024, HU-033, HU-034, HU-036, HU-037, HU-043, HU-044, HU-058, HU-061, HU-062, HU-072, HU-073, HU-075, HU-077, HU-083, HU-084, HU-085, HU-092, HU-093, HU-094, HU-102, HU-103, HU-111, HU-115

## Release 3 — Diferenciais

HU-038, HU-039, HU-045, HU-057, HU-059, HU-064, HU-065, HU-076, HU-086, HU-095, HU-096, HU-104, HU-116

## Decisões em aberto

1. Stack tecnológica (ex.: Odoo customizado vs. aplicação própria — Django/Node + React).
2. Gateway de pagamento (Mercado Pago, Pagar.me, Asaas, Stripe…).
3. Modelo de taxa de serviço e calendário de repasse.
4. Política de cancelamento (prazo mínimo antes do evento) — validar com jurídico.
5. Check-in: PWA web ou app nativo.
