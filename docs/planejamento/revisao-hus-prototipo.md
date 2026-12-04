# Revisão: HUs × protótipo × fluxos

Situação em 04/12/2026 das HUs do MVP (Release 1) contra o [protótipo](../../prototipo/README.md) e o [fluxo de telas](fluxo-de-telas.md). O mapa menu × telas × HUs está nas [histórias de usuário](historias-de-usuario.md#mapa-da-administração-menu--telas--hus).

## 1. Resumo

- **Administrador e portaria:** todas as HUs do MVP têm tela no protótipo (assistente T01–T07, painel E01–E06, kits K01–K03, cupons C01–C04, cadastros A01, A02 e A04, configurações S01–S08, financeiro F01–F03, relatórios R01, portaria P01–P03).
- **Comprador:** eventos (B01), kits e compra com cupom (K04–K07), Meus ingressos (B08) e Ingresso para entrada (B09) têm protótipo. Login, página do evento completa e checkout pago estão só em wireframe (fluxo de telas).
- **Inconsistências da revisão anterior (C1 a C15):** todas fechadas, resolvidas, decididas ou retiradas.

## 2. Matriz HU × tela (MVP)

Códigos de tela do [protótipo](../../prototipo/README.md); **W** = só wireframe no fluxo de telas.

| Épico | HU | Tela |
|---|---|---|
| EP01 | HU-001 Cadastro de comprador | W · fluxo de telas (login antes do pagamento) |
|  | HU-002 Login e recuperação de senha | W |
|  | HU-003 Dados da produtora | S01 |
|  | HU-004 Equipe: convite e usuários | S06 |
|  | HU-005 Perfis de acesso | S07 |
|  | HU-007 Conta de recebimento e meios de pagamento | S02 |
| EP02 | HU-010 Criar evento | T02 · T03 · T04 · T05 |
|  | HU-011 Estágios do evento (kanban) | T01 |
|  | HU-012 Publicar evento | T05 · T07 |
|  | HU-015 Múltiplas sessões | T03 |
|  | HU-016 Perguntas de inscrição | E04 |
|  | HU-017 Adiar evento | E05 |
|  | HU-018 Cancelar evento | E05 (cancelar) |
|  | HU-140 Assistente de criação em etapas | T02 · T03 · T04 · T05 |
|  | HU-141 Salvamento automático de rascunho | T02 |
|  | HU-142 Pré-visualização da página do evento | T06 |
|  | HU-143 Checklist de publicação | T05 |
|  | HU-144 Criação rápida de ingressos e lotes | T04 |
|  | HU-145 Imagens do evento (carrossel) e capa | T02 |
|  | HU-147 Agendar publicação e abertura de vendas | T05 · E01 (datas agendadas) |
| EP03 | HU-020 Cadastro de locais | A01 · T03 |
| EP04 | HU-030 Tipos de ingresso | T04-lista |
|  | HU-031 Lotes com virada automática | T04 (lotes no formulário do ingresso) |
|  | HU-032 Meia-entrada | A02 |
|  | HU-035 Cortesias | E03 |
| EP05 | HU-040 Página inicial / vitrine | B01 |
|  | HU-041 Busca e filtros | W · B01 |
|  | HU-042 Página do evento | W · B02 · prévia T06 |
| EP06 | HU-050 Reserva temporária no carrinho | S03 |
|  | HU-051 Dados dos participantes | W · B05 |
|  | HU-052 Aplicar cupom | K06 (cupom de kit) · W · B06 |
|  | HU-053 Pagamento via PIX | S02 |
|  | HU-054 Pagamento com cartão de crédito | S02 · K07 |
|  | HU-055 Taxa de conveniência (opcional) | S01 |
|  | HU-056 Confirmação do pedido e envio do ingresso | B09 · K06-confirmado |
|  | HU-057 Pagamento via boleto | S02 |
| EP07 | HU-060 Meus ingressos | B08 |
|  | HU-063 Solicitar cancelamento/reembolso | W |
|  | HU-066 Exportar/excluir meus dados | S08 (pedido do titular) |
| EP08 | HU-070 Check-in por QR Code | P01 |
|  | HU-071 Check-in manual | P03 |
|  | HU-074 Alerta de meia-entrada | P02 |
| EP09 | HU-080 Painel financeiro do evento | F01 |
|  | HU-081 Recebimentos na conta da produtora | F01 |
|  | HU-082 Gestão de reembolsos | F02 |
| EP10 | HU-090 Cupons de desconto | C01 · C02 |
|  | HU-091 Comunicações automáticas agendadas | S05 (modelos) |
|  | HU-130 Criação rápida de cupom | C02 · C04 |
|  | HU-131 Tipos de desconto | C02 |
|  | HU-132 Regras de uso do cupom | C03 |
|  | HU-134 Link com cupom aplicado | C04 |
|  | HU-135 Gerenciar cupons (pausar, duplicar, editar) | C01 |
| EP11 | HU-100 Painel do evento (vendas em tempo real) | E01 |
|  | HU-101 Lista de participantes | E02 · R01 |
| EP12 | HU-112 Regras de venda | S03 |
|  | HU-113 Trilha de auditoria | S08 |
|  | HU-114 Gestão de consentimentos (LGPD) | S08 |
| EP13 | HU-120 Confirmar pedido gratuito | K06-gratuito |
|  | HU-121 Confirmar pagamentos de forma consistente | W · B07 |
|  | HU-122 Recuperar falhas de emissão e entrega | B08 (e-mail com falha, Emitindo ingresso) |
| EP14 | HU-160 Cadastrar kit | K02 |
|  | HU-161 Regras de desconto e validade por item do kit | K02 |
|  | HU-162 Desconto a definir | K03 |
|  | HU-163 Vender ou emitir o kit | K04 |
|  | HU-164 Cupons individuais do kit | K05 |
|  | HU-165 Comprar ingresso com cupom de kit | K06 |
|  | HU-167 Painel de kits | K01 · E01 |
|  | HU-168 Kits na página do evento | K04 |
|  | HU-181 Abrir e fechar a venda de kits e de ingressos | E01 |
|  | HU-182 Caixa antecipado dos kits | F01 · E01 |
| EP15 | HU-171 Tipos de entrada e regras de meia-entrada | A02 |
|  | HU-172 Políticas e textos legais | S04 |
|  | HU-173 Modelos de e-mail | S05 |
|  | HU-175 Clientes e pedidos | A04 |
|  | HU-176 Equipe da portaria por evento | E06 |
|  | HU-177 Regras gerais dos cadastros | A01, A02 e A04 (regras comuns) |
|  | HU-179 Manter categorias de evento | A07 (só em administracao.html) |
|  | HU-180 Acompanhar solicitações de privacidade | S08 |

## 3. Telas que faltam no protótipo

Lado do comprador, nesta ordem:
1. Cadastro de comprador e login (HU-001, HU-002).
2. Página do evento completa: descrição, local, sessões e kits juntos (HU-042, HU-168).
3. Checkout pago sem cupom: Pix e cartão para ingresso avulso (HU-050 a HU-055).
4. Cancelamento e reembolso pelo comprador (HU-063).

## 4. Não alterar (decisões do usuário)

| Tema | Decisão |
|---|---|
| Compra | Kit e ingresso exigem conta de comprador; não há convidado; o CPF vem da conta (HU-001) |
| Reserva | 5 min, configurável (HU-112) |
| Cartão | Link do banco pela Cobranca-API; parcelas e "sem juros até" configuráveis (HU-054, HU-007) |
| Meios de pagamento | Configurados separadamente para kits e para ingressos (HU-007) |
| Taxa de conveniência | No cadastro da produtora: R$, % ou não cobrar; não se aplica a cortesias e cupom de kit (HU-055) |
| Check-in offline | Release 2 (HU-072) |
| Local | Exemplo UNIFEMM, 600 lugares por sessão, sem setores; cadastro de local completo (HU-020) |
| Porte | 2 eventos de 2 sessões, cerca de 400 ingressos vendidos por sessão |
| Cupom de kit | Só na Inteira; com outro cupom ou na Meia: "Cupom não disponível para esta compra" (HU-164, HU-165) |
| Cortesia | Via cupom de 100% (aparece também em Cupons) ou via kit sem cobrança para a conta do comprador, contado como kit vendido; situação "Enviado" até a compra; todos listados em Cupons; sem limite separado (HU-035) |
| Limite por CPF | Não há (HU-112) |
| Combo | Não há (HU-074 trata só da meia-entrada) |
| Patrocinador e parceiros | Não há |
