# Manual da Bilheteria

A Bilheteria vende ingressos na porta, no dia da sessão. O dinheiro **não passa pelo sistema**: você recebe em dinheiro, no cartão ou no Pix da maquininha, e o sistema só registra a venda. O ingresso já sai com a entrada feita.

## Sumário

1. [Entrar](#1-entrar)
2. [Fluxo da venda](#2-fluxo-da-venda)
3. [Escolher a sessão](#3-escolher-a-sessão)
4. [Fazer uma venda](#4-fazer-uma-venda)
5. [Vendas da sessão](#5-vendas-da-sessão)
6. [Desfazer uma venda](#6-desfazer-uma-venda)
7. [Boas práticas](#7-boas-práticas)

## 1. Entrar

Aceite o convite por e-mail e crie a sua senha. Depois, entre em `/entrar/`: você cai direto em **Bilheteria**.

## 2. Fluxo da venda

```mermaid
flowchart TD
  A[Escolher a sessão] --> B[Quantidade de cada ingresso]
  B --> C{Tem meia?}
  C -->|Sim| D[Conferir o documento e marcar]
  C -->|Não| E[Como a pessoa pagou]
  D --> E
  E --> F[Receber na maquininha ou em dinheiro]
  F --> G[Registrar venda e liberar entrada]
  G --> H{Informou o e-mail?}
  H -->|Sim| I[Nome e e-mail: ingresso enviado]
  H -->|Não| J[Pessoa entra direto]
```

## 3. Escolher a sessão

A lista mostra só as sessões que ainda não acabaram. A venda vai até o fim da sessão (ou 3 horas depois do início, se a sessão não tiver término).

<img src="../imagens/aplicacao/APP-146-bilheteria-sessoes.png" alt="Bilheteria: escolha da sessão" width="420">

## 4. Fazer uma venda

1. Informe a quantidade de cada ingresso (até 50 por venda). Os ingressos ocultos também aparecem aqui.
2. Com meia-entrada, confira o documento e marque `Conferi o documento da meia-entrada`.
3. Escolha como a pessoa pagou: **dinheiro**, **cartão na maquininha** ou **Pix na maquininha**.
4. Receba o valor **antes** de registrar.
5. Se a pessoa quiser os ingressos por e-mail, informe nome e e-mail (opcional).
6. Clique em `Registrar venda e liberar entrada`.

Exemplo na Mostra de Dança: 2 Inteiras de R$ 50,00 em dinheiro = R$ 100,00.

<img src="../imagens/aplicacao/APP-147-bilheteria-venda.png" alt="Bilheteria: nova venda e vendas da sessão" width="420">

O sistema respeita os lugares e o estoque: se a sessão esgotar, a venda é recusada.

## 5. Vendas da sessão

Abaixo do formulário ficam as vendas da sessão, com os totais por meio (dinheiro, cartão, Pix). Use esses totais para conferir o caixa no fim do turno. As vendas também aparecem para o Financeiro em Recebimentos e no borderô.

## 6. Desfazer uma venda

Errou a quantidade ou o meio? `Desfazer venda` em até **15 minutos**, com o motivo. Desfazer cancela o pedido e a entrada e devolve os lugares. Depois desse prazo, só o Administrador ou o Produtor desfazem.

Se você já recebeu o dinheiro, devolva à pessoa ao desfazer: o sistema não faz devolução.

## 7. Boas práticas

- Receba primeiro, registre depois.
- Confira o documento antes de vender meia.
- Feche o turno conferindo os totais por meio com o dinheiro do caixa e o relatório da maquininha. O sistema não tem abertura e fechamento de caixa.
- Dúvidas comuns: [FAQ](faq.md#bilheteria).
