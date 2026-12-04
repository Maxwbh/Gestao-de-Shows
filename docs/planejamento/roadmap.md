# Roadmap Sugerido

Proposta inicial de releases, para validação com o time e os stakeholders.

## Release 1 — MVP: vender e validar ingressos

**Tecnologia:** Django + PostgreSQL + API REST. Stack aprovada em 03/12/2026. Ver [arquitetura](arquitetura.md).

**Ordem de construção — 1º o administrador:** (1) criar o evento com o ingresso do espetáculo, (2) criar os cupons, (3) venda de kits. Só depois a jornada do comprador (vitrine, checkout, compra com cupom de kit) e o check-in. Detalhes em "Prioridade 1 — Jornada do administrador" nas HUs.

Objetivo: um produtor consegue publicar um show, vender ingressos online e fazer o check-in.

**Cliente foco: Escola de Dança Expressar (decisão de 03/12/2026).** O MVP precisa rodar o festival de fim de ano da escola: a venda de kits e a venda de ingressos abrem e fecham separadamente, manualmente ou por data (HU-181, HU-147). A venda de kits vem antes: o padrão comum (editável) é abrir os kits cerca de 90 dias antes, por uns 30 dias, com o dinheiro pagando a produção (HU-182), e abrir os ingressos 30 a 40 dias antes, quando os titulares de kit compram os ingressos com os cupons, junto com o público. Publicar o evento não exige ingresso cadastrado (HU-012, HU-143). O festival tem 2 sessões, com cerca de 400 ingressos vendidos por sessão (HU-015). Comprar kit ou ingresso exige conta de comprador (HU-001); não há compra como convidado. O carrossel de imagens (HU-145) entrou no MVP em 04/12/2026. Na jornada do comprador, a **compra do kit** vem primeiro, porque é a primeira coisa que a escola vende; a compra de ingressos, com ou sem cupom de kit, vem depois. Detalhes em [visão do produto](visao-do-produto.md#21-cliente-foco-escola-de-dança-expressar).

| Épico | HUs |
|---|---|
| EP01 Contas e Permissões | HU-001, HU-002, HU-003, HU-004, HU-005, HU-007 |
| EP02 Eventos | HU-010, HU-011, HU-012, HU-015, HU-016, HU-017, HU-018, HU-140, HU-141, HU-142, HU-143, HU-144, HU-145, HU-147 |
| EP03 Local do evento | HU-020 |
| EP04 Ingressos | HU-030, HU-031, HU-032, HU-035 |
| EP05 Vitrine | HU-040, HU-041, HU-042 |
| EP06 Checkout | HU-050, HU-051, HU-052, HU-053, HU-054, HU-055, HU-056, HU-057 |
| EP07 Participante | HU-060, HU-063, HU-066 |
| EP08 Check-in | HU-070, HU-071, HU-074 |
| EP09 Financeiro | HU-080, HU-081, HU-082 |
| EP10 Marketing | HU-090, HU-091, HU-130, HU-131, HU-132, HU-134, HU-135 |
| EP11 Relatórios | HU-100, HU-101 |
| EP12 Admin/LGPD | HU-112, HU-113, HU-114 |
| EP15 Cadastros da administração | HU-171, HU-172, HU-173, HU-175, HU-176, HU-177, HU-179, HU-180 |
| EP13 Confirmação, emissão e entrega | HU-120, HU-121, HU-122 |
| EP14 Kits de ingressos | HU-160, HU-161, HU-162, HU-163, HU-164, HU-165, HU-167, HU-168, HU-181, HU-182 |

**Primeira entrega de ponta a ponta:** criar um show pelo assistente (HU-140), configurar o ingresso (Inteira e, se o evento tiver, Meia) e um lote (HU-144), criar um cupom na revisão (HU-130), publicar e abrir a venda de ingressos (HU-181). Pelo link do evento, aplicar o cupom no checkout (HU-052), confirmar pedido gratuito ou pagamento Pix, emitir o QR Code e validar a entrada. Testar disputa pela última unidade, confirmação repetida e reprocessamento de entrega antes do piloto.

**Ingresso no MVP (decisão de 03/12/2026):** cada sessão tem **1 ingresso do espetáculo**, sem setor e sem lugar marcado; o público senta **em qualquer lugar**. Preços Inteira e Meia-entrada; a meia é configurável por evento: tipos, regra de preço e quantidade (HU-032, HU-171) e capacidade por sessão (ex.: 600 no UNIFEMM). PCD e cadeirantes ficam fora do sistema: a equipe acomoda quem precisa na entrada. Testar a disputa pela última unidade da sessão.

## Release 2 — Operação profissional

HU-006, HU-146, HU-133, HU-136, HU-137, HU-013, HU-014, HU-019, HU-033, HU-034, HU-036, HU-037, HU-043, HU-044, HU-058, HU-061, HU-062, HU-072, HU-075, HU-077, HU-083, HU-084, HU-085, HU-092, HU-093, HU-094, HU-102, HU-103, HU-115, HU-174

## Release 3 — Mapa e diferenciais

**Release 3: mapa do espaço, setores e lugares numerados** — material na branch `release-3-mapa-setores` (HUs, protótipo e wireframes).

HU-038, HU-039, HU-045, HU-064, HU-065, HU-076, HU-086, HU-095, HU-096, HU-104, HU-116

## Decisões em aberto

1. Escolher a hospedagem da aplicação e da Cobranca-API.
2. Confirmar o banco único (C6 recomendado, por ser o único com cartão), o convênio, as taxas reais do contrato C6 e o fluxo de estorno do cartão. Os pagamentos usam a Cobranca-API e são recebidos diretamente pela produtora.
3. ~~Cobrar ou não taxa de conveniência do comprador.~~ Decidido: configurável na produtora; a Expressar não cobra (padrão).
4. Política de cancelamento (prazo mínimo antes do evento) — validar com jurídico.
5. Check-in: PWA web ou app nativo.
6. Testar no sandbox do C6 o link com parcelas fixas e `juros_por=loja`.
7. ~~Destino dos cupons de 100% não usados até o fim das vendas.~~ Decidido em 04/12/2026: expiram, sem reembolso nem crédito (HU-164).
8. ~~Alterações depois de vendas: troca de local e redução de capacidade.~~ Decidido em 04/12/2026: o sistema mostra aviso (importante, se a capacidade ficar abaixo dos ingressos comprados) e o administrador trata fora do sistema (HU-015).
