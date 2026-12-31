# Manual do Cliente

Como comprar ingressos e kits dos espetáculos da Escola de Dança Expressar, receber o ingresso e entrar no evento. O exemplo é a compradora **Maria**, comprando para a **Mostra de Dança Contemporânea** (Inteira R$ 50,00, Meia R$ 25,00, cupom MOSTRA20).

## Sumário

1. [Criar a conta](#1-criar-a-conta)
2. [Fluxo da compra](#2-fluxo-da-compra)
3. [Escolher o evento e os ingressos](#3-escolher-o-evento-e-os-ingressos)
4. [Carrinho e cupom](#4-carrinho-e-cupom)
5. [Participantes](#5-participantes)
6. [Pagamento](#6-pagamento)
7. [Receber e usar o ingresso](#7-receber-e-usar-o-ingresso)
8. [Meus ingressos](#8-meus-ingressos)
9. [Kits](#9-kits)
10. [Cancelar e pedir reembolso](#10-cancelar-e-pedir-reembolso)
11. [Corrigir o nome ou o e-mail](#11-corrigir-o-nome-ou-o-e-mail)

## 1. Criar a conta

Você monta o carrinho sem conta. Para continuar, `Criar conta` pede nome completo, e-mail, CPF, celular e senha, e o aceite dos Termos de Uso. Receber novidades por e-mail é opcional.

Depois, confirme o e-mail pelo link que chega (vale por 3 dias). Sem confirmar, não dá para finalizar a compra.

![Criar conta](../imagens/aplicacao/APP-30-criar-conta.png)

Esqueceu a senha? `Esqueci minha senha` manda um link válido por 1 hora.

## 2. Fluxo da compra

```mermaid
flowchart TD
  A[Vitrine] --> B[Página do evento]
  B --> C[Sessão e quantidades]
  C --> D[Carrinho: cupom opcional]
  D --> E[Entrar ou criar conta]
  E --> F[Continuar: lugares reservados]
  F --> G[Participantes e aceite da política]
  G --> H{Total}
  H -->|R$ 0,00| I[Confirmar ingresso]
  H -->|Pago| J[Pix ou cartão]
  J --> K[Pagamento confirmado]
  I --> L[Ingresso por e-mail e em Meus ingressos]
  K --> L
  L --> M[QR na portaria]
```

## 3. Escolher o evento e os ingressos

A vitrine mostra os próximos eventos. A busca acha por nome, local ou cidade. Com a venda aberta, cada cartão mostra o menor preço ("A partir de R$ 40,00" ou "Gratuito") e avisa **Últimos ingressos** ou **Esgotado**. Antes de a venda abrir, o cartão diz quando ela começa ou "Vendas em breve".

![Vitrine](../imagens/aplicacao/APP-20-vitrine.png)

Na página do evento, escolha a **sessão** (quando o evento acontece em mais de um lugar, cada sessão mostra o local e a cidade) e a quantidade de cada tipo com os botões − e +. O botão diz quantos ingressos vão ao carrinho ("Adicionar 2 ingressos"). A página mostra também o local com o mapa, a política de cancelamento e o botão `Fale com a produtora pelo WhatsApp`.

![Página do evento](../imagens/aplicacao/APP-21-pagina-com-compra.png)

Tem um **código de acesso** (pré-venda para famílias de alunos, por exemplo)? Use `Tenho um código de acesso` na página.

## 4. Carrinho e cupom

Cada ingresso pode ter um cupom, e você escolhe onde usar:

- O botão de `Tenho um cupom`, ao lado do resumo, põe o código em cada ingresso que ainda não tem cupom, até o saldo de usos, e diz em quantos (`Aplicar aos 5 ingressos`).
- **Escolher os ingressos**, logo abaixo, mostra a lista dos ingressos sem cupom: desmarque os que não devem receber o código, e o botão acompanha (`Aplicar a 2 ingressos`; sem nenhum marcado, `Selecione um ingresso`, desativado). Se o código estiver errado, a sua escolha volta marcada para você corrigir só o código. Depois de aplicar, a mensagem diz quantos ficaram com desconto e o total, por exemplo "Agora 4 de 5 ingressos com desconto · total R$ 144,00".
- **Cupom neste ingresso**, abaixo de cada ingresso, usa o código só ali. Os códigos já usados no pedido aparecem como `Usar <código> neste ingresso`.
- **Remover desconto deste ingresso** tira o cupom só daquele ingresso. Ele fica sem desconto até você aplicar de novo nele, e assim você guarda usos do kit para outra compra.
- **Remover do pedido** tira o código de todos os ingressos.

O total, a economia, os usos que sobram e "N de M ingressos com desconto" mudam na hora. Os mesmos botões aparecem no **Pagamento**, até você gerar o Pix ou pagar com cartão.

Exemplo com cinco Inteiras de R$ 80,00, um cupom de 100% com 3 usos e outro de 20%:

| Ingressos | Preço | Desconto | A pagar |
|---|---|---|---|
| 1 a 3 · 100% em cada | R$ 240,00 | R$ 240,00 | R$ 0,00 |
| 4 · 20% | R$ 80,00 | R$ 16,00 | R$ 64,00 |
| 5 · sem cupom | R$ 80,00 | R$ 0,00 | R$ 80,00 |
| **Total** | **R$ 400,00** | **R$ 256,00** | **R$ 144,00** |

O resumo mostra **4 de 5 ingressos com desconto**. Se você remover o desconto do 4º, o total vai para R$ 160,00 e 3 de 5. O cupom do kit vale só na Inteira: na Meia, a tela mostra "Cupom não disponível para esta compra".

![Carrinho com cupom](../imagens/aplicacao/APP-23-carrinho-com-cupom.png)

`Continuar` **reserva os lugares por alguns minutos** (o tempo aparece na tela). Se o tempo acabar, os lugares voltam à venda e você pode montar o carrinho de novo.

## 5. Participantes

Cada ingresso pede o **nome e o e-mail de quem vai** ao evento. O primeiro vem com os seus dados. Cada pessoa recebe o próprio ingresso por e-mail.

Os ingressos aparecem por evento e por sessão (data e horário), com um selo discreto do tipo: `Inteira`, `Meia`, `60+`, `PCD`. Com ingressos de 2 ou mais eventos, passe de um evento a outro pelas setas, pelos pontos ou deslizando o dedo no cartão do evento.

- **Mesma pessoa em outra sessão ou evento:** em `Usar dados de outra sessão`, escolha a pessoa já preenchida. Só o nome e o e-mail são copiados; o tipo do ingresso continua o mesmo.
- **No celular,** o total e o botão principal ficam sempre no rodapé. `Ver resumo` mostra todos os ingressos; tocar num deles leva ao campo. Enquanto faltar alguém, o botão diz qual ingresso preencher (`Preencher ingresso 3`, `Ir ao próximo evento`).

No final, um aceite só vale para toda a compra: leia a política (ou as políticas, se os eventos tiverem políticas diferentes), marque `Li e aceito` e clique em `Ir para pagamento`.

![Participantes](../imagens/aplicacao/APP-24-participantes.png)

## 6. Pagamento

**Pix**

1. `Gerar Pix` mostra o QR Code e o código copia e cola, com o prazo (normalmente 15 minutos).
2. Pague no app do seu banco.
3. A tela muda sozinha quando o banco confirma.

<img src="../imagens/aplicacao/APP-29-celular-pix.png" alt="Pix no celular" width="300">

**Cartão de crédito**

Escolha as parcelas na lista (abaixo dela aparece o valor de cada uma e, com juros, o total) e clique em `Pagar`. Você digita o cartão **no site do banco**, não no nosso. Ao voltar, a tela confere o pagamento sozinha.

![Pagamento com cartão](../imagens/aplicacao/APP-66-pagamento-cartao.png)

Com total R$ 0,00 (cortesia ou cupom de 100%), o botão é `Confirmar ingresso`, sem pagamento.

![Compra confirmada](../imagens/aplicacao/APP-27-compra-confirmada.png)

Em **Comprovante do pagamento**, na mesma tela, ficam o número do pedido, o desconto (se houve), o total, o meio (Pix, cartão com o número de parcelas) e a data e hora do pagamento.

## 7. Receber e usar o ingresso

Cada participante recebe um e-mail com o PDF e um link que abre o ingresso, sem precisar de conta. O e-mail traz também o convite para a agenda (Google, Outlook ou arquivo .ics) e, quando disponível, os botões da Carteira do Google e da Apple Wallet.

Na portaria, mostre o **QR Code** no celular ou impresso. Embaixo do QR há um código curto, caso a leitura falhe. Leve o documento se o ingresso for meia-entrada.

<img src="../imagens/aplicacao/APP-31-celular-ingresso.png" alt="Ingresso no celular" width="300">

## 8. Meus ingressos

No topo ficam **Eventos**, **Meus ingressos** e **Carrinho**; o seu nome abre o menu da conta, com **Meus kits**, **Perfil e segurança** (seu nome e sua senha) e **Sair**.

`Meus ingressos` agrupa os ingressos por evento e sessão, com `Abrir ingresso` e `Baixar PDF`. Pedidos ainda sem pagamento ficam no alto, com o link para voltar ao Pix. Se alguém comprou um ingresso no seu nome, ele aparece aqui com o selo "Comprado por" (depois que você confirmar o e-mail).

![Meus ingressos](../imagens/aplicacao/APP-28-meus-ingressos.png)

Na tela do pedido, você vê se cada pessoa recebeu e abriu o ingresso e pode `Reenviar ingresso`.

## 9. Kits

O kit é um pacote comprado antes, que dá **cupons de desconto** para os ingressos. Exemplo: o Kit Expressar dá 100% de desconto em 5 ingressos e 20% em outros 10. O kit não reserva lugar: os ingressos são escolhidos quando a venda abrir.

1. Na página do evento, em **Kits e pacotes**, clique em `Comprar kit`.
2. Escolha a quantidade, aceite as regras do kit e pague (Pix, cartão ou, se disponível, **Pix Automático** em parcelas mensais).
3. Os cupons chegam por e-mail e ficam em `Meus kits`.
4. Quando a venda de ingressos abrir, você recebe um e-mail. Em `Meus kits`, `Usar cupom` abre a página com o código já preenchido.

![Meus kits](../imagens/aplicacao/APP-61-meus-kits.png)

No **Pix Automático**, a 1ª parcela é paga no QR, que também autoriza as próximas no app do banco. Se uma parcela atrasar, os cupons ficam suspensos e `Meus kits` mostra `Pagar parcela com Pix`.

## 10. Cancelar e pedir reembolso

Em `Meus ingressos`, `Cancelar ingresso` (ou `Cancelar o kit` em Meus kits):

| Situação | Resultado |
|---|---|
| Até 7 dias depois da compra e até 48 h antes da sessão | Cancelado na hora, com devolução |
| Fora desse prazo | Vai para análise da produtora; você recebe a resposta por e-mail |
| Ingresso já usado ou sessão que passou | Não aparece para cancelar |
| Kit com algum cupom já usado | Não pode ser cancelado |

O Pix volta para a conta que pagou. No cartão, o estorno é feito pela produtora no banco e aparece na fatura.

![Cancelar ingressos](../imagens/aplicacao/APP-78-cancelar-ingressos.png)

Se o evento for **adiado**, você recebe um e-mail com a nova data e pode pedir o reembolso integral dentro do prazo informado. Se for **cancelado**, o reembolso é feito automaticamente.

## 11. Corrigir o nome ou o e-mail

Digitou errado o nome ou o e-mail de um participante? Na tela do pedido, `Corrigir dados` (normalmente 1 vez por ingresso, até 24 h antes da sessão). O QR Code não muda e o ingresso corrigido é enviado de novo. Para trocar a pessoa, fale com a produtora.

<img src="../imagens/aplicacao/APP-117-corrigir-participante.png" alt="Corrigir dados do participante" width="420">

Dúvidas comuns: [FAQ](faq.md#cliente).
