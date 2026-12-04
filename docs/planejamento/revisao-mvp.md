# Gestão de Shows
**Um projeto M&S do Brasil**

## Parecer sobre as histórias de usuário

Situação em 04/12/2026: 116 histórias de usuário nesta branch. A construção começa pelo administrador: (1) evento, (2) cupons, (3) kits; depois a jornada do comprador e o check-in ([roadmap](roadmap.md)). Mapa, setores e lugares numerados estão na Release 3 (branch `release-3-mapa-setores`).

| Prioridade | HUs | Critério de aceite | Situação |
|---|---|---|---|
| P0 | [HU-010](historias/EP02-gestao-de-eventos/HU-010-criar-evento.md), 012, 140 a 145 | Assistente em 4 etapas; checklist calculado com correção direta; publicar sem ingresso; dados mantidos ao voltar | **Feito no protótipo** |
| P0 | [HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), 030, 031, 032, 050 | Um saldo de capacidade por sessão. Venda avulsa e compra com cupom (de kit, promocional ou de cortesia) consultam o mesmo saldo. Dois pedidos pela última unidade resultam em uma reserva | **Implementação** (regra de banco e transação) |
| P0 | [HU-052](historias/EP06-carrinho-checkout-e-pagamento/HU-052-aplicar-cupom.md), 090, 130 a 135 | Cupom promocional é regra de preço. O link preenche o código; o servidor valida elegibilidade, vigência, saldo e total. Se o desconto mudar, mostrar o novo total e pedir confirmação | **Feito no protótipo** (C01–C04); validação no servidor na implementação |
| P0 | [HU-160](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-160-cadastrar-kit.md) a 165, 181 | Cupom de kit é um por item do kit, com quantidade de usos ou ilimitado; cada uso vale 1 Inteira, vinculado ao item e à versão do kit; o último uso disputado vai para um pedido só. Não reserva lugar. Venda de kits e de ingressos abrem e fecham separadamente | **Feito no protótipo** (K01–K07, E01) |
| P0 | [HU-053](historias/EP06-carrinho-checkout-e-pagamento/HU-053-pagamento-via-pix.md), 056, 120 a 122 | Pedido, pagamento, emissão e entrega separados. Pix pendente mostra tempo e status. Pagamento confirmado depois da reserva expirar vai para tratamento financeiro. Falha de e-mail não impede baixar o ingresso | **Implementação** (wireframe B05–B07) |
| P0 | [HU-017](historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md), 018, 082, 163 a 165 | Kit só é reembolsado inteiro e se nenhum uso foi feito, inclusive no cancelamento do evento. Uso não gasto expira no fim das vendas, sem reembolso nem crédito | **Decidido**; telas E05 e F02 |
| P0 | [HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md), 052, 171 | Meia configurável por evento; máximo de Meias começa vazio; abaixo de 40% só alerta. Cupom de kit não vale na Meia | **Decidido**; validação jurídica antes de automatizar |
| P1 | [HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), 051, 066, 114 | Comprar exige conta de comprador. O CPF fica na conta e vem dela em toda compra; nenhuma tela de compra pede CPF digitado | **Decidido** |
| P1 | [HU-005](historias/EP01-contas-e-permissoes/HU-005-perfis-de-acesso.md), 070, 071, 074, 075, 113, 176 | Perfis separados (administrador, produtor, financeiro, portaria); responsável pela portaria é o Administrador ou Produtor. Sessão confirmada e sempre visível. QR e busca manual com as mesmas regras: recusa outra sessão, cancelado ou já usado e registra operador, hora e origem. Duas leituras simultâneas geram uma entrada. Contagem básica por sessão; modo de teste não conta presença; falha de conexão mostra "entrada não confirmada" | **Feito no protótipo** (S07, P01–P03); concorrência na implementação |

## Processo operacional

| Ordem | Fluxo | Resultado verificável |
|---|---|---|
| 1 · Administrador | Rascunho → data e local → ingresso → cupom opcional → prévia e checklist → publicar | Criar um show e uma promoção sem sair do assistente |
| 2 · Cupons | Cupom rápido, link com cupom, regras de uso | Cupom aplicado pelo link, validado no servidor |
| 3 · Kits | Cadastrar kit → abrir venda de kits → comprar e pagar o kit → gerar cupons → comprar ingresso com cupom → check-in | O kit é vendido antes dos ingressos e o cupom dá desconto na compra normal |
| 4 · Comprador e portaria | Página pública → sessão e quantidade → reserva → login → total e cupom → Pix ou cartão → emissão → check-in | Venda ponta a ponta com disputa pela última unidade, confirmação repetida e falha de e-mail |

## Arquitetura aprovada (03/12/2026)

**Django + PostgreSQL em monólito modular**, interface web responsiva e um processo de tarefas assíncronas. Páginas renderizadas no servidor para painel, vitrine e checkout; JavaScript localizado para assistente e leitura de QR. Ver [arquitetura.md](arquitetura.md).

Alternativas avaliadas na época: Oracle APEX + ORDS (bom para operação interna com Oracle disponível) e Odoo Eventos (bom se o negócio adotar Odoo). Não foram escolhidas.

**Divisão do sistema.** Produtora e permissões, eventos e catálogo, capacidade e reservas, preços e cupons, pedidos e pagamentos, kits e cupons de kit, emissão e portaria. PostgreSQL é a fonte de verdade de capacidade e pedidos; reservas têm prazo; restrições impedem dupla venda da última unidade e dupla emissão. Uma única produtora (decisão de 02/12/2026).

**Integrações.** Pagamento pela Cobranca-API e um serviço de e-mail. Persistir eventos recebidos e chaves de idempotência; registrar tarefas de emissão e entrega na mesma transação que confirma o pedido. O caixa mostra o valor pago (pagos − reembolsos); taxas do banco ficam no extrato, fora do produto.

## Identidade M&S do Brasil

Assinatura: **Gestão de Shows · um projeto M&S do Brasil**, no README, no rodapé do painel e no rodapé da vitrine. Identidade M&S v0.7 aprovada. O organizador do evento aparece identificado separadamente no checkout.

## Referências

- [M&S do Brasil](https://msbrasil.inf.br/) e [Gestão de Contratos, referência de assinatura](https://github.com/Maxwbh/Gestao-Contrato/blob/docs/readme-msbrasil/README.md).
- [Django: transações](https://docs.djangoproject.com/en/5.2/topics/db/transactions/).
- [Odoo Eventos 20: venda de ingressos](https://www.odoo.com/documentation/20.0/applications/marketing/events/sell_tickets.html) e [credenciamento](https://www.odoo.com/documentation/20.0/applications/marketing/events/registration_desk.html).
- [Decreto 8.537/2015](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2015/decreto/d8537.htm) e [Decreto 9.404/2018](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/decreto/d9404.htm), referências para validação jurídica da meia-entrada.
