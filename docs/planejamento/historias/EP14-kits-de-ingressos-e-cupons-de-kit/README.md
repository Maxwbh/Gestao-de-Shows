# EP14 — Kits de ingressos e cupons de kit

[Índice das HUs](../README.md)

> **Conceito.** Um **kit** é um pacote vendido **ao público, na venda de kits (`/VendaKit/`), separada da página do evento** (usuário, 30/12/2026), que dá direito a **vários cupons de desconto** com regras próprias. Ao confirmar a venda do kit, o sistema gera **um cupom por item do kit**, com uma **quantidade de usos** (ex.: 5) ou **usos ilimitados**; cada uso vale 1 ingresso (usuário, 04/12/2026). Cada compra do kit gera cupons próprios daquele comprador. Não existe troca de cupom por ingresso: o ingresso é sempre **comprado** na tela de compra normal (sessão, tipo Inteira ou Meia, quantidade) e o comprador **inclui o cupom** em cada ingresso; o mesmo código pode ser usado em vários ingressos, no mesmo pedido ou em compras diferentes, até acabarem os usos. O cupom de kit vale só na Inteira. O desconto pode ser de qualquer valor (R$) ou percentual, inclusive 100% (o pedido sai por R$ 0,00, mas continua sendo uma compra).

> **Exemplo principal: Kit Expressar** (definição do usuário, 03/12/2026). **5 ingressos gratuitos + 10 ingressos com X%**: cada kit vendido gera **2 cupons**, um de **100% com 5 usos** e um de **X% com 10 usos**; cada uso vale **1 ingresso Inteira** do espetáculo, em qualquer sessão do evento. **X é definido no cadastro** ou fica **a definir** e o administrador informa depois, antes de abrir a venda de ingressos ([HU-162](HU-162-desconto-a-definir.md)). Os códigos são únicos por kit vendido; o ingresso é comprado na tela de compra com o cupom (o de 100% sai por R$ 0,00). Sem reserva de lugares (o público senta em qualquer lugar).

> **Kit antes do evento definido** (usuário, 10/12/2026). O kit é o subsídio que a escola usa para montar o espetáculo. Na venda dos kits, o evento está **só idealizado**: tem o nome, mas não tem data, local nem capacidade confirmados. Depois da venda dos kits, a escola busca o local e a data que comportam o público esperado e cadastra as sessões ([HU-015](../EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)). Por isso o kit não depende de sessão, local, capacidade nem ingresso cadastrado; esses dados só são exigidos para abrir a venda de ingressos.

> **Cadastro, não lista fixa.** O administrador cadastra **quantos kits quiser**, combinando livremente os elementos abaixo. O Kit Expressar e os 5 exemplos adicionais são **configurações que o cadastro precisa suportar** (e viram cenários de teste); não são os kits do sistema.

**Elementos configuráveis**

| Nível | Elemento | Opções |
|---|---|---|
| Kit | Nome, descrição, código (prefixo dos cupons) | Livre |
| Kit | Preço do kit | R$ 0,00 ou mais |
| Kit | Quantidade de kits à venda e período de venda | Livre |
| Item (1 ou mais por kit) | Usos do cupom (1 cupom por item) | 1 ou mais, ou ilimitado |
| Item | Tipo de entrada permitido | Inteira (o cupom de kit não vale na Meia, usuário, 04/12/2026) |
| Item | Tipo de desconto | Percentual (até 100%) · valor fixo (R$) por ingresso · a definir |
| Item | Validade do cupom | Até a data · de uma data a outra · a partir de uma data · sem prazo (até o fim das vendas) |
| Item | Papel do item | Ingresso do kit, ou **desconto extra** (cupom adicional) |

**Exemplo principal e exemplos adicionais de configuração que o cadastro deve suportar**

| Exemplo | Itens | Desconto | Validade | O que exercita |
|---|---|---|---|---|
| **Kit Expressar** (principal) | Cupom de 5 usos + cupom de 10 usos | 100% no de 5 usos; **X%** no de 10 usos (X definido no cadastro, ex.: 20%, ou **a definir**) | Sem prazo (até o fim das vendas) | Dois itens; cupom de 100%; percentual definido ou pendente ([HU-162](HU-162-desconto-a-definir.md)) |
| 1 | Cupom de 5 usos + desconto extra de 10% | 100% no de 5 usos; 10% no extra, com **usos ilimitados** | Extra válido até a data X | Dois itens; desconto extra ilimitado, em várias compras |
| 2 | Cupom de 5 usos | 10% em cada uso | De x a y | Percentual com período |
| 3 | Cupom de 3 usos | 5% em cada uso | A partir do dia z | Validade que começa no futuro |
| 4 | Cupom de 3 usos | **A definir** pelo administrador; a venda de ingressos só abre depois da definição | Até o dia X | Desconto pendente ([HU-162](HU-162-desconto-a-definir.md)) |
| 5 | Cupom de 2 usos | 100% | Sem prazo | Cupom de 100% recusado na Meia |

> Os exemplos vêm da lista inicial do negócio (nela havia dois "Kit 3"; o segundo virou o Exemplo 4). Em 04/12/2026, com o cupom de kit só na Inteira, o antigo Exemplo 5 (2 Inteira + 3 Meia) foi removido. O antigo Exemplo 6, que prendia o item a um setor do mapa, virou o Exemplo 5, preso à Inteira.

**Decisões do negócio (02/12/2026)**
1. Kits são vendidos **ao público**, na venda de kits (`/VendaKit/`); a página do evento não mostra kits (30/12/2026).
2. Um item pode ser um **desconto extra**: cupom adicional para comprar mais ingressos (ex.: o 10% do Exemplo 1, com usos ilimitados), não desconto no preço do kit.
3. Item com **cupom de 100%** (ex.: os 5 gratuitos do Kit Expressar; Exemplos 1 e 5): a compra do ingresso com o cupom sai por R$ 0,00.
4. Desconto "a definir" não informado: a **venda de ingressos do evento não abre** até o administrador definir o valor (usuário, 04/12/2026; substitui a regra anterior de compra sem desconto).
5. **Sem taxa de conveniência:** o produto não cobra taxa em nenhuma venda (usuário, 11/12/2026).

**Decisões do usuário (04/12/2026)**
6. Comprar o kit exige conta de comprador ([HU-001](../EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md)); os dados do titular vêm da conta.
7. O cupom de kit vale **só na Inteira**. Na Meia, a tela mostra "Cupom não disponível para esta compra".
8. **Um cupom por ingresso** (usuário, 09/12/2026): o mesmo ingresso não recebe dois cupons ("Cupom não disponível para esta compra"). Ingressos diferentes do mesmo pedido podem ter cupons diferentes, inclusive um de kit e outro promocional.
9. Cupons de kit não usados até o fim das vendas, inclusive os de 100%, **expiram**, sem reembolso nem crédito.
10. Reembolso do kit inteiro só se nenhum uso dos seus cupons foi feito; sem reembolso parcial ([HU-082](../EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)).
11. Não há cadastro de parceiros (usuário, 04/12/2026).
12. **Um cupom por item, com usos** (usuário, 04/12/2026): o kit gera um cupom por item, com quantidade de usos ou ilimitado (ex.: 100% com 5 usos + 10% ilimitado). Cada uso vale 1 Inteira; os usos podem ser gastos em várias compras. Qualquer pessoa com o código usa com a própria conta até acabarem os usos. Outro comprador do mesmo kit recebe outros códigos.
13. **Evento só idealizado na venda dos kits** (usuário, 10/12/2026): publicar o evento e vender kits não exigem data, local nem capacidade. Sem data e local, o evento não tem página de evento e aparece só na vitrine de kits (30/12/2026). O comprador do kit vê "Data e local a definir" e aceita isso antes de pagar. O painel mostra "Usos de cupons disponíveis: N" como referência para estimar o público e escolher local e data ([HU-182](HU-182-caixa-antecipado-dos-kits.md)).
14. **Kit independente do desconto** (usuário, 30/12/2026): o valor arrecadado com o kit não serve só para virar desconto no ingresso; também financia o evento. Por isso o painel aceita kit pago mesmo em evento de entrada gratuita ou com desconto pequeno, sem bloqueio nem aviso; o cartão público só não mostra o valor dos descontos quando ele é zero. Desde a 2ª revisão de UX (31/12/2026) o cartão diz "Até R$ X em descontos nos ingressos" no lugar de "Economize até": é o desconto bruto, sem tirar o preço do kit.
15. **Cupom em ingresso de R$ 0,00** (usuário, 30/12/2026): fica como está. O cupom é aceito e gasta 1 uso mesmo sem desconto; o carrinho mostra "0 de 1 ingresso com desconto", e o comprador pode tirar o cupom do ingresso antes de continuar.

**Revisão das HUs do EP14 (30/12/2026)**, depois da separação entre kit e evento:
- A HU-168 "Kits na página do evento" deixou de existir ("não existe venda de kit no evento"); os critérios ainda válidos estão na [HU-197](HU-197-vitrine-de-kits.md) Vitrine de kits (`/VendaKit/`). [HU-160](HU-160-cadastrar-kit.md), [HU-163](HU-163-vender-ou-emitir-o-kit.md), [HU-181](HU-181-abrir-e-fechar-a-venda-de-kits.md) e este README falam da vitrine de kits, e não mais da página do evento.
- Correções de texto: [HU-160](HU-160-cadastrar-kit.md) tirou o botão "Usar modelo Expressar" (retirado em 29/12/2026) e o link de auditoria passou a apontar para a [HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md); [HU-163](HU-163-vender-ou-emitir-o-kit.md) registra o cartão (desde 18/12/2026); [HU-165](HU-165-aplicar-cupons-de-kit-na-compra.md) tirou a "taxa" do resumo (sem taxa desde 11/12/2026); [HU-167](HU-167-painel-de-kits.md) registra a busca de cupom (desde 19/12/2026); [HU-181](HU-181-abrir-e-fechar-a-venda-de-kits.md) alinha o e-mail da abertura da venda de ingressos com a [HU-164](HU-164-cupons-do-kit.md) (códigos e link de compra com o cupom) e diz que evento sem data e local não tem página de evento.
- **Pendências implementadas em 30/12/2026:** lembrete à produtora 7 e 1 dia antes da abertura agendada da venda de ingressos com desconto a definir ([HU-162](HU-162-desconto-a-definir.md)); filtro por titular, CSV e reenvio do e-mail dos cupons nas vendas do kit ([HU-167](HU-167-painel-de-kits.md)). A trilha de auditoria citada nas HUs ([HU-113](../EP12-administracao-do-sistema-e-lgpd/HU-113-trilha-de-auditoria.md)) está na versão futura; a aplicação já registra as mudanças de kit e de venda.
- **Teste como usuário (30/12/2026):** a administradora cadastrou pela tela 10 kits em 2 eventos (5 na Mostra, 5 no Recital, com 1 ou 2 cupons, desconto em % ou em R$, cupom ilimitado, uso com prazo e desconto a definir) e abriu a venda de kits do Recital com confirmação; o comprador viu a vitrine `/VendaKit`, entrou para comprar, comprou 2 kits de um evento e 1 de outro com Pix simulado e conferiu os cupons em Meus kits. Corrigido: o cartão mostrava "Economize até R$ 0,00" e "Economize até Sem limite: Cupom 1 é ilimitado" (agora só um valor maior que zero), e a tela de compra dizia só "Pix", embora o pagamento ofereça os meios aceitos pela organização. O painel aceita vender kit pago em evento de entrada gratuita (Inteira R$ 0,00); é o esperado, ver a decisão 14.
- **Teste do uso dos cupons na compra de ingressos (30/12/2026):** pelo navegador, com Pix simulado. Passou: "Usar cupom" em Meus kits leva ao evento e o cupom entra sozinho nas Inteiras do carrinho; 2 Inteiras + 1 Meia com 30% pagas por R$ 95,00 e o saldo foi a 2 de 6; 8 Inteiras com cupom de 6 usos dão desconto em 6, e um segundo cupom cobre as outras 2; cupom de outro evento ("não vale para este evento"), código inexistente e cupom na Meia ("vale só na Inteira") são recusados; a reserva separa os usos e "Voltar ao carrinho" os devolve; outra conta usa o código (em minúsculas também); cupom de 100% leva a total R$ 0,00 e "Confirmar ingresso" sem pagamento. Corrigido: "Usar CÓDIGO neste ingresso" era sugerido na Meia, no carrinho e no Pagamento, e recusado ao clicar; agora só aparece nos ingressos em que o cupom vale. Em ingresso de R$ 0,00 (Recital), "Aplicar" gasta 1 uso do cupom sem desconto ("0 de 1 ingresso com desconto"); fica assim, ver a decisão 15.
- As telas K04 do protótipo mostram a versão anterior (kits na página do evento) e ficam só como referência do cartão e da compra.

## HUs

<!-- indice:inicio -->
| HU | Título | Prioridade | Origem |
|---|---|---|---|
| [HU-160](HU-160-cadastrar-kit.md) | Cadastrar kit | M | NV |
| [HU-161](HU-161-regras-de-desconto-e-validade-por-item.md) | Regras de desconto e validade por item do kit | M | NV |
| [HU-162](HU-162-desconto-a-definir.md) | Desconto a definir | M | NV |
| [HU-163](HU-163-vender-ou-emitir-o-kit.md) | Vender ou emitir o kit | M | NV |
| [HU-164](HU-164-cupons-do-kit.md) | Cupons do kit | M | NV |
| [HU-165](HU-165-aplicar-cupons-de-kit-na-compra.md) | Aplicar cupons de kit na compra de ingressos | M | NV |
| [HU-167](HU-167-painel-de-kits.md) | Painel de kits | M | NV |
| [HU-181](HU-181-abrir-e-fechar-a-venda-de-kits.md) | Abrir e fechar a venda de kits e de ingressos | M | NV |
| [HU-182](HU-182-caixa-antecipado-dos-kits.md) | Caixa antecipado dos kits | M | NV |
| [HU-183](HU-183-regerar-cupom-de-kit-vazado.md) | Regerar cupom de kit vazado | M | NV |
| [HU-184](HU-184-pix-automatico-do-kit.md) | Pix Automático do kit | G | NV |
| [HU-197](HU-197-vitrine-de-kits.md) | Vitrine de kits (/VendaKit) | M | NV |
<!-- indice:fim -->
