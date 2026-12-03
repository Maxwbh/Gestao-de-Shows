# Roadmap Sugerido

Proposta inicial de releases, para validação com o time e os stakeholders.

## Release 1 — MVP: vender e validar ingressos

**Tecnologia:** Django + PostgreSQL + API REST. Stack aprovada em 03/12/2026. Ver [arquitetura](arquitetura.md).

**Ordem de construção — 1º o administrador:** (1) criar o evento, (2) criar os cupons, (3) definir os espaços no mapa do local, (4) venda de kits. Só depois a jornada do comprador (vitrine, checkout, compra com cupom de kit) e o check-in. Detalhes em "Prioridade 1 — Jornada do administrador" nas HUs.

Objetivo: um produtor consegue publicar um show, vender ingressos online e fazer o check-in.

**Cliente foco: Escola de Dança Expressar (decisão de 03/12/2026).** O MVP precisa rodar o festival de fim de ano da escola: a venda de kits e a venda de ingressos abrem e fecham separadamente, manualmente ou por data (HU-181, HU-147). O normal é kits 90 a 120 dias antes, com o dinheiro pagando a produção (HU-182), e ingressos cerca de 60 dias antes, quando os titulares de kit compram os ingressos com os cupons, junto com o público. O festival tem mais de uma sessão (HU-015). Na jornada do comprador, a **compra do kit** vem primeiro, porque é a primeira coisa que a escola vende; a compra de ingressos, com ou sem cupom de kit, vem depois. Detalhes em [visão do produto](visao-do-produto.md#21-cliente-foco-escola-de-dança-expressar).

| Épico | HUs |
|---|---|
| EP01 Contas e Permissões | HU-001, HU-002, HU-003, HU-004, HU-005, HU-007 |
| EP02 Eventos | HU-010, HU-011, HU-012, HU-015, HU-016, HU-017, HU-018, HU-140, HU-141, HU-142, HU-143, HU-144, HU-147 |
| EP03 Local, Setores e Assentos | HU-020, HU-021, HU-022, HU-023, HU-025, HU-026, HU-028, HU-029 |
| EP04 Ingressos | HU-030, HU-031, HU-032, HU-035 |
| EP05 Vitrine | HU-040, HU-041, HU-042 |
| EP06 Checkout | HU-050, HU-051, HU-052, HU-053, HU-054, HU-055, HU-056, HU-057 |
| EP07 Participante | HU-060, HU-063, HU-066 |
| EP08 Check-in | HU-070, HU-071, HU-074 |
| EP09 Financeiro | HU-080, HU-081, HU-082 |
| EP10 Marketing | HU-090, HU-091, HU-130, HU-131, HU-132, HU-134, HU-135 |
| EP11 Relatórios | HU-100, HU-101 |
| EP12 Admin/LGPD | HU-112, HU-113, HU-114 |
| EP15 Cadastros da administração | HU-170, HU-171, HU-172, HU-173, HU-175, HU-176, HU-177, HU-178, HU-179, HU-180 |
| EP13 Confirmação, emissão e entrega | HU-120, HU-121, HU-122 |
| EP14 Kits de ingressos | HU-160, HU-161, HU-162, HU-163, HU-164, HU-165, HU-166, HU-167, HU-168, HU-181, HU-182 |

**Primeira entrega de ponta a ponta:** criar um show pelo assistente (HU-140), configurar um setor e um lote (HU-144), criar um cupom na revisão (HU-130) e publicar. Pelo link do evento, aplicar o cupom no checkout (HU-052), confirmar pedido gratuito ou pagamento Pix, emitir o QR Code e validar a entrada. Testar disputa pela última unidade, confirmação repetida e reprocessamento de entrega antes do piloto.

**Mapa do local no MVP:** o administrador desenha os setores (ex.: VIP, Central, Lateral, PCD) e liga cada um a uma categoria de ingresso (HU-025, HU-026). Cada setor é **área livre** (só quantidade) ou **assentos numerados** no modelo sala de cinema (HU-022, HU-023); o mesmo local pode misturar os dois. O comprador vê o mapa na página do evento (HU-028). A **cota PCD é do evento todo** e soma os lugares reservados de todos os setores (HU-029). Testar a disputa pelo mesmo lugar e a liberação automática da cota 24 h (ou 72 h) antes do evento.

## Release 2 — Operação profissional

HU-006, HU-027, HU-145, HU-146, HU-133, HU-136, HU-137, HU-013, HU-014, HU-019, HU-024, HU-033, HU-034, HU-036, HU-037, HU-043, HU-044, HU-058, HU-061, HU-062, HU-072, HU-073, HU-075, HU-077, HU-083, HU-084, HU-085, HU-092, HU-093, HU-094, HU-102, HU-103, HU-174

## Release 3 — Diferenciais

HU-038, HU-039, HU-045, HU-059, HU-064, HU-065, HU-076, HU-086, HU-095, HU-096, HU-104, HU-116

## Decisões em aberto

1. Escolher a hospedagem da aplicação e da Cobranca-API.
2. Confirmar banco do Pix, convênio C6 e fluxo de estorno do cartão. Os pagamentos usam Cobranca-API e são recebidos diretamente pela produtora.
3. Cobrar ou não taxa de conveniência do comprador (não há repasse).
4. Política de cancelamento (prazo mínimo antes do evento) — validar com jurídico.
5. Check-in: PWA web ou app nativo.
