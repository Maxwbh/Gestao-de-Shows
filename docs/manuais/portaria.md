# Manual da Portaria

A Portaria confere os ingressos na entrada, pelo celular. Você só vê os eventos em que o Produtor colocou você na equipe da portaria, e o acesso vale até 24 h depois da última sessão.

## Sumário

1. [Antes do evento](#1-antes-do-evento)
2. [Fluxo da entrada](#2-fluxo-da-entrada)
3. [Começar o turno](#3-começar-o-turno)
4. [Ler o ingresso](#4-ler-o-ingresso)
5. [O que cada cor quer dizer](#5-o-que-cada-cor-quer-dizer)
6. [Meia-entrada](#6-meia-entrada)
7. [Buscar sem o QR](#7-buscar-sem-o-qr)
8. [Sem internet](#8-sem-internet)
9. [Testar o leitor](#9-testar-o-leitor)
10. [Boas práticas](#10-boas-práticas)

## 1. Antes do evento

1. O Administrador cadastra você e marca os espetáculos em que você trabalha. Abra o e-mail e crie a sua senha pelo link.
2. Com isso você já entra na **Portaria** desses eventos. O Produtor também pode incluir você na aba Equipe e entradas do evento.
3. No dia, use o celular com a bateria carregada e o navegador aberto em `/portaria/` (o Produtor tem o QR da tela de check-in).

## 2. Fluxo da entrada

```mermaid
flowchart TD
  A[Entrar] --> B[Confirmar a sessão de trabalho]
  B --> C[Ler o QR ou digitar o código]
  C --> D{Resultado}
  D -->|Verde| E[Entrada liberada: deixe passar]
  D -->|Laranja: meia| F{Documento confere?}
  F -->|Sim| G[Documento conferido · confirmar entrada]
  F -->|Não| H[Recusar]
  D -->|Vermelho ou roxo| I[Não deixe passar e oriente]
  D -->|Cinza: sem conexão| J[Consultar resultado]
  E --> C
  G --> C
  H --> C
  I --> C
  J --> D
```

## 3. Começar o turno

Entre em `/entrar/` com o seu e-mail e senha: você cai direto no check-in. Se tiver mais de um evento, escolha o evento. Depois, **confirme a sessão** em que está trabalhando (data e hora). O topo mostra a sessão e quantos já entraram; `Trocar sessão` muda. O seu nome, no topo, abre **Minhas funções** e, se você também for de outra área (como Financeiro ou Bilheteria), **Trocar área**. **Perfil e segurança** troca o seu nome e a sua senha.

<img src="../imagens/aplicacao/APP-47-checkin-sessao.png" alt="Confirmar a sessão de trabalho" width="300">

Cada celular vira um leitor ("Leitor 1", "Leitor 2"), para saber por onde a pessoa entrou.

## 4. Ler o ingresso

No celular com câmera, escolha no topo como ler. O aparelho lembra a escolha:

- **Câmera:** aponte para o QR do ingresso (no celular da pessoa ou no PDF impresso). O campo de digitar fica escondido, para o teclado não cobrir a câmera. Para digitar um código, toque em `Digitar o código`.
- **Leitor ou digitar:** com leitor Bluetooth, basta ler: o código entra no campo, que já fica pronto. Sem QR legível, digite o **código curto** que aparece embaixo do QR e toque em `Validar`.
- Câmera negada ou sem câmera: a tela avisa "Câmera indisponível" e volta para o campo, sem perder a sessão.

Depois de cada resultado, toque em `Ler próximo QR Code`; no modo Câmera, a câmera abre de novo.

## 5. O que cada cor quer dizer

| Cor | Mensagem | O que fazer |
|---|---|---|
| Verde | Entrada liberada | Deixe passar |
| Vermelho | Já utilizado (com leitor, hora e operador) | Não deixe passar; chame o responsável se a pessoa insistir |
| Roxo | Outra sessão (com a data) | Oriente a voltar na sessão do ingresso |
| Vermelho | Outro evento, cancelado ou código inválido | Não deixe passar; oriente a falar com a produtora |
| Laranja | Meia-entrada | Confira o documento (veja abaixo) |
| Cinza | Sem conexão | Veja [Sem internet](#8-sem-internet) |

<p>
<img src="../imagens/aplicacao/APP-48-checkin-liberado.png" alt="Entrada liberada" width="260">
<img src="../imagens/aplicacao/APP-49-checkin-ja-utilizado.png" alt="Já utilizado" width="260">
</p>

Cada ingresso só entra uma vez, mesmo com dois leitores ao mesmo tempo.

## 6. Meia-entrada

A tela fica laranja e **nada é gravado** até você decidir:

- documento válido (carteira de estudante, documento de idade etc.): `Documento conferido · confirmar entrada`;
- sem documento: `Recusar`, e a pessoa vai à bilheteria completar o valor ou à produtora.

<img src="../imagens/aplicacao/APP-50-checkin-meia.png" alt="Meia-entrada" width="300">

## 7. Buscar sem o QR

`Buscar` acha o ingresso por nome, CPF ou nº do pedido, só na sessão confirmada. Confira o nome com o documento e toque em `Confirmar entrada`. A busca ignora acentos ("Joao" acha "João").

<img src="../imagens/aplicacao/APP-51-checkin-busca.png" alt="Busca manual" width="300">

## 8. Sem internet

Se a conexão cair no meio de uma leitura, a tela diz "Sem conexão · entrada não confirmada". Quando voltar, toque em `Consultar resultado`: se a entrada chegou a ser gravada, aparece "Entrada confirmada". Não leia o mesmo ingresso de novo sem consultar: ele pode aparecer como já utilizado.

## 9. Testar o leitor

Antes de abrir os portões, use `Testar leitor`: é o **Modo de teste**, nada é gravado. Leia um ingresso real para ver se a câmera e o leitor funcionam, sem dar a entrada.

<img src="../imagens/aplicacao/APP-52-checkin-teste.png" alt="Teste do leitor" width="300">

## 10. Boas práticas

- Confirme a sessão certa antes da primeira leitura.
- Aumente o brilho do celular da pessoa se o QR não ler.
- Entrada liberada por engano? Avise o Produtor: ele pode **desfazer a entrada** no painel.
- Ingressos vendidos na bilheteria já saem com a entrada feita: a pessoa entra sem passar pelo leitor.
- Dúvidas comuns: [FAQ](faq.md#portaria).
