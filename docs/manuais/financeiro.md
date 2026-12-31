# Manual do Financeiro

O Financeiro acompanha o dinheiro dos eventos: o que entrou, os reembolsos, a conferência com o banco e as contestações de cartão. O dinheiro cai direto na conta da produtora (Pix e cartão do C6): não há repasse nem taxa de conveniência. Taxas do banco ficam no extrato, fora do sistema.

## Sumário

1. [Entrar](#1-entrar)
2. [Fluxo do dinheiro](#2-fluxo-do-dinheiro)
3. [Recebimentos](#3-recebimentos)
4. [Reembolsos](#4-reembolsos)
5. [Conciliação](#5-conciliação)
6. [Clientes e pedidos](#6-clientes-e-pedidos)
7. [Chargebacks](#7-chargebacks)
8. [Participantes e borderô](#8-participantes-e-borderô)
9. [Rotina sugerida](#9-rotina-sugerida)

## 1. Entrar

Entre em `/entrar/`. Você cai em **Recebimentos**. O menu tem só o que o Financeiro usa: o grupo **Financeiro** (Recebimentos, Reembolsos, Conciliação, Chargebacks) e o acesso direto a **Clientes e pedidos**. O nome no canto superior direito abre o menu da conta: **Minhas funções** (o que você pode fazer e em quais espetáculos), **Trocar área** (quando você atua em mais de uma), **Perfil e segurança** (seu nome e sua senha) e **Sair**.

Em Recebimentos, os atalhos **Reembolsos**, **Participantes** e **Borderô** abrem o evento inteiro, sem o período escolhido, e a tela avisa isso.

![Recebimentos, a tela inicial do Financeiro](../imagens/manuais/MAN-01-financeiro-inicio.png)

## 2. Fluxo do dinheiro

```mermaid
flowchart TD
  A[Cliente paga Pix ou cartão] --> B[Banco avisa o sistema]
  B --> C[Pedido pago e ingressos emitidos]
  C --> D[Recebimentos]
  C --> E{Cliente pede cancelamento?}
  E -->|No prazo| F[Reembolso na hora]
  E -->|Fora do prazo| G[Reembolsos: Financeiro aprova ou recusa]
  F --> H{Meio}
  G --> H
  H -->|Pix| I[Devolução automática pelo banco]
  H -->|Cartão| J[Fazer no banco: estornar no portal do C6 e anexar o comprovante]
  D --> K[Conciliação diária com o banco]
  K -->|Divergência| L[Resolver]
```

## 3. Recebimentos

Escolha o evento e, se quiser, o período (dd/mm/aaaa). Os cartões mostram:

| Cartão | O que é |
|---|---|
| Receita bruta | Ingressos e kits pelo preço de tabela |
| Descontos | Cupons, cupons de kit e cortesias |
| Pagos | Ingressos e kits pagos (no cartão parcelado, com o acréscimo) |
| Reembolsos | Concluídos e pendentes |
| **Valor pago** | Pagos − reembolsos |

Abaixo, os valores **por meio de pagamento** (Pix, cartão, Bilheteria: dinheiro, cartão ou Pix na maquininha) e **por tipo de ingresso**.

A lista **Recebimentos por pedido** traz o CPF completo (para a prestação de contas da Lei Rouanet). Em **Situação do pedido**, filtre Pago, Aguardando pagamento, Reembolso pendente, Parcialmente reembolsado ou Reembolsado: o filtro vale para a lista e para o CSV, e os cartões de totais seguem o período. O botão diz quantos pedidos vão no arquivo, por exemplo `Exportar CSV (12 pedidos)`. O CSV abre no Excel e fica na auditoria. O borderô é por sessão e não usa o período.

Nas abas de **Reembolsos**, os números entre parênteses contam só o que você vê: os eventos liberados para o seu perfil, o evento escolhido e a busca.

Exemplo, na Mostra de Dança: 7 ingressos, receita bruta R$ 325,00; Pix R$ 50,00, cartão R$ 125,00, bilheteria em dinheiro R$ 100,00 e Pix na maquininha R$ 50,00.

A aba **Kits (caixa antecipado)** mostra quanto já entrou com os kits, dia a dia, para a escola planejar as contratações antes da venda de ingressos.

![Caixa antecipado dos kits](../imagens/manuais/FINANCEIRO-92-caixa-dos-kits.png)

## 4. Reembolsos

`Reembolsos` tem as abas **Pendentes**, **Fazer no banco**, **Concluídos**, **Recusados** e **Todos**, com busca por pedido, nome ou e-mail.

![Fila de reembolsos](../imagens/manuais/FINANCEIRO-81-reembolsos.png)

**Pedido em análise** (fora dos 7 dias da compra ou a menos de 48 h da sessão):

1. Abra o pedido e leia o histórico.
2. `Aprovar` cancela os ingressos e devolve o valor; `Recusar` exige o motivo, que vai ao cliente por e-mail. Na recusa, os ingressos continuam valendo.

![Reembolso em análise](../imagens/manuais/FINANCEIRO-82-reembolso-em-analise.png)

**Cartão (Fazer no banco)**: o sistema ainda não estorna cartão sozinho.

1. Estorne o valor no portal do C6.
2. Volte ao reembolso, anexe o comprovante e marque como concluído.

![Reembolso de cartão para fazer no banco](../imagens/manuais/FINANCEIRO-83-reembolso-cartao.png)

**Pix Automático** (kit parcelado): também é "Fazer no banco", e o valor devolvido nunca passa do que já foi pago.

**Reembolso manual**: `Reembolso manual` busca o pedido pelo número, escolhe os ingressos e exige o motivo. Use quando o cliente pede por WhatsApp ou e-mail.

![Reembolso manual](../imagens/manuais/FINANCEIRO-84-reembolso-manual.png)

## 5. Conciliação

`Conciliação` confere as cobranças de um período (até 31 dias) com o banco. Cada diferença vira uma divergência:

| Divergência | O que fazer |
|---|---|
| Pago no banco e não no sistema | Conferir o pedido; o cliente pode estar sem ingresso |
| Pago no sistema e não no banco | No cartão, pode ser estorno ou chargeback: registrar |
| Valor diferente | Conferir o extrato |
| Pix recebido sem pedido | Identificar quem pagou e devolver ou vincular |
| Não consultada | O banco não respondeu; conferir de novo depois |

Cada divergência diz a origem (a conciliação e o período, e quem a rodou ou se foi a automática) e o meio da cobrança. `Resolver` pede o que foi feito. Todo dia o sistema confere o dia anterior e manda e-mail ao Administrador e ao Financeiro se achar divergência nova. Vendas da bilheteria ficam fora (o dinheiro não passa pelo banco).

![Conciliação](../imagens/manuais/FINANCEIRO-143-conciliacao.png)

## 6. Clientes e pedidos

`Clientes e pedidos` acha o comprador por nome, e-mail, CPF, nº do pedido ou participante. O contato aparece **mascarado**; `Revelar contato` mostra tudo e fica na auditoria.

Na ficha, você pode:

- `Reenviar` o ingresso ou os cupons do kit (a tela mostra pedido, sessão e destino antes de enviar);
- `Corrigir nome` do participante até o check-in, com motivo;
- `Abrir reembolso` e `Registrar chargeback`.

![Ficha do cliente](../imagens/manuais/FINANCEIRO-105-ficha-do-cliente.png)

## 7. Chargebacks

O banco avisa a contestação do cartão por fora do sistema; registre à mão em `Chargebacks` ou na ficha do cliente:

1. Nº do pedido, valor contestado, data do aviso do banco e motivo.
2. O pedido sai do caixa, os ingressos ainda não usados passam a ser recusados na portaria e os cupons do kit são cancelados.
3. Quando o banco decidir, registre o resultado: **ganha** devolve tudo como estava; **perdida** devolve os lugares à venda.

A lista mostra o motivo e a próxima ação de cada contestação, com há quantos dias ela está aberta.

![Registrar chargeback](../imagens/manuais/FINANCEIRO-144-registrar-chargeback.png)

![Chargeback em contestação](../imagens/manuais/FINANCEIRO-145-chargeback-aberto.png)

## 8. Participantes e borderô

Em `Recebimentos`, com o evento escolhido, os links **Participantes** e **Borderô** abrem as abas do evento que o Financeiro pode consultar.

- **Participantes**: a lista por ingresso, com busca e `Exportar CSV` (o Financeiro não reenvia).
- **Borderô**: o fechamento de cada sessão, com `Baixar PDF para assinar` e CSV. Antes do fim da sessão, aparece **Parcial**.

![Borderô da sessão](../imagens/manuais/FINANCEIRO-107-bordero.png)

![PDF do borderô para assinar](../imagens/aplicacao/APP-108-bordero-pdf.png)

## 9. Rotina sugerida

| Quando | O quê |
|---|---|
| Todo dia | Ler o e-mail da conciliação; olhar Reembolsos › Pendentes e Fazer no banco |
| Toda semana | Exportar os recebimentos dos eventos à venda |
| Depois de cada sessão | Baixar o borderô assinado |
| No fim do evento | Conferir o valor pago com o extrato e guardar o CSV para a prestação de contas |

Dúvidas comuns: [FAQ](faq.md#financeiro).
