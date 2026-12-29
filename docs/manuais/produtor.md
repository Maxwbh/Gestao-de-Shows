# Manual do Produtor

O Produtor monta os eventos, abre e fecha as vendas, cuida de kits, cupons, cortesias, e-mails e da equipe da portaria, e acompanha os números. O Administrador faz tudo isso também.

## Sumário

1. [Entrar](#1-entrar)
2. [Fluxo de um evento](#2-fluxo-de-um-evento)
3. [Criar o evento (assistente)](#3-criar-o-evento-assistente)
4. [Publicar e abrir as vendas](#4-publicar-e-abrir-as-vendas)
5. [Painel do evento](#5-painel-do-evento)
6. [Kits e cupons de kit](#6-kits-e-cupons-de-kit)
7. [Cupons de desconto](#7-cupons-de-desconto)
8. [Cortesias](#8-cortesias)
9. [Participantes](#9-participantes)
10. [Portaria do evento](#10-portaria-do-evento)
11. [E-mails](#11-e-mails)
12. [Adiar, cancelar e encerrar](#12-adiar-cancelar-e-encerrar)
13. [Incentivo à cultura](#13-incentivo-à-cultura)
14. [Locais, duplicar e modelos](#14-locais-duplicar-e-modelos)
15. [Boas práticas](#15-boas-práticas)

## 1. Entrar

Entre em `/entrar/`. Você cai em **Meus eventos**, com os eventos que o seu acesso permite ver. O rascunho mostra a etapa em que parou (`Continuar rascunho`); o publicado abre o painel do evento. O nome no canto superior direito abre o menu da conta: **Minhas funções** (o que você pode fazer e em quais espetáculos), **Trocar área** (quando você atua em mais de uma), **Perfil e segurança** (seu nome e sua senha) e **Sair**. Nas telas de um evento, o alto do menu lateral mostra o **Evento atual**. No assistente de criação, `‹ Voltar a eventos` leva de volta à lista.

![Meus eventos do Produtor](../imagens/manuais/MAN-02-produtor-inicio.png)

## 2. Fluxo de um evento

O exemplo é o **Festival Expressar**: os kits são vendidos meses antes, ainda sem data e local, para financiar o espetáculo; depois a data é anunciada e os ingressos são vendidos.

```mermaid
flowchart TD
  A[1. Básico: nome, imagens, descrição] --> B{Data e local já definidos?}
  B -->|Não| B1[Definir depois]
  B -->|Sim| B2[2. Sessões e local]
  B1 --> C[3. Ingressos ou Configurar depois]
  B2 --> C
  C --> D[4. Revisar e publicar]
  D --> E[Página no ar]
  E --> K[Vender kits]
  K --> F[Cadastrar data e local]
  F --> G[Titulares de kit recebem o aviso]
  G --> H[Abrir venda de ingressos]
  H --> I[Portaria no dia]
  I --> J[Borderô e encerramento]
```

## 3. Criar o evento (assistente)

`Meus eventos › Criar evento` abre o assistente em 4 etapas. O rascunho **salva sozinho** 2,5 s depois de cada alteração ("Salvo às HH:MM").

**Etapa 1. Básico**

- Nome do evento (o único campo obrigatório para o rascunho).
- Imagens: até 10, JPG, PNG ou WebP, até 5 MB, mínimo 1200×600. A primeira é a capa.
- Descrição e, em `Mais opções`, a classificação etária.

![Etapa Básico](../imagens/manuais/PRODUTOR-03-basico.png)

**Etapa 2. Data e local**

- Cada sessão tem data, horário e local. Exemplo: 19/12/2026 16:30, UNIFEMM — Auditório principal.
- **Limite de venda deste evento** é quantos lugares você vende em cada sessão (não pode passar da capacidade do local).
- `Duplicar` copia uma sessão; `Remover` só funciona sem vendas.
- Sem data ainda? `Definir depois` segue sem sessão: a página pode ser publicada e vender kits.

![Etapa Data e local](../imagens/manuais/PRODUTOR-04-data-e-local.png)

![Erros de sessão repetida e capacidade acima do local](../imagens/manuais/PRODUTOR-05-data-e-local-erros.png)

**Etapa 3. Ingresso**

Escolha um modelo: Gratuito, Inteira + Meia, Só inteira ou Em branco. Exemplo da Mostra: Inteira R$ 50,00 e Meia R$ 25,00.

- A tela mostra o resultado enquanto você preenche: preço 0,00 ganha o selo **Gratuito**, e com meia-entrada ligada aparece o preço da meia (ex.: "Meia R$ 25,00").
- Em `Mais opções`: descrição, meia por percentual ou valor, tipos de meia aceitos, máximo de meias por sessão, limite por pedido, período de vendas e visibilidade. As datas de venda só aparecem com **Datas próprias**, e o código de acesso só com **Oculto**.
- **Oculto (só com código ou link)**: o ingresso só aparece para quem tem o código. Exemplo: "Pré-venda famílias de alunos", código `ALUNOS2026`.
- Dúvida sobre um campo? Use o **ⓘ** ao lado do nome.

![Etapa Ingresso](../imagens/manuais/PRODUTOR-07-ingresso.png)

> O alerta de 40% de meias é só aviso; não impede salvar.

## 4. Publicar e abrir as vendas

**Etapa 4. Revisar e publicar** mostra o resumo e **O que falta**, separado por ação:

| Para… | Precisa de |
|---|---|
| Publicar a página | Sem sessão: só o nome. Com sessões: nome, categoria, 1 imagem e sessões válidas |
| Abrir a venda de kits | Um kit e a conta de recebimento |
| Abrir a venda de ingressos | Data, local, 1 imagem, ingresso, conta de recebimento (se pago) e nenhum kit com desconto a definir |

Escolha **publicar agora** ou **agendar**, a visibilidade (**Pública** ou **Só por link**) e cada venda (fechada, aberta ou por data). O botão diz o que vai acontecer, por exemplo `Publicar e abrir venda de ingressos`, e o quadro ao lado responde "alguém já pode comprar?".

![Revisar e publicar](../imagens/manuais/PRODUTOR-12-revisar.png)

`Corrigir em …` leva direto ao campo com problema e `Salvar e voltar à revisão` traz de volta.

Use `Pré-visualizar` (no topo de todas as etapas) para ver a página como o público verá, no computador e no celular.

![Prévia](../imagens/manuais/PRODUTOR-14-previa.png)

Publicado, a tela traz o link do evento e o botão de compartilhar no WhatsApp.

![Seu evento está no ar](../imagens/manuais/PRODUTOR-17-publicado.png)

## 5. Painel do evento

O painel tem as abas **Visão geral**, **Sessões e ingressos**, **Kits e cupons**, **Participantes**, **Equipe e entradas**, **Borderô** e **Incentivo**, com o seletor de sessão no topo. Atualiza a cada minuto. No celular, as abas ficam em **Seções do evento**, que mostra a seção atual e abre a lista. **Mais ações** separa Configurar, Divulgar e reutilizar e Alterar programação; Cancelar evento fica à parte.

![Painel do evento](../imagens/manuais/PRODUTOR-43-painel-do-evento.png)

Em **Sessões e ingressos**, cada venda tem `Abrir` ou `Fechar` na hora, com confirmação do efeito. As compras já pagas não mudam.

![Confirmar fechar a venda](../imagens/manuais/PRODUTOR-67-confirmar-fechar-venda.png)

A aba **Borderô** fecha a sessão: ingressos por tipo e preço, cortesias, reembolsos, resultado da bilheteria e público pelo check-in. `Baixar PDF para assinar` gera o A4 com os campos de assinatura. Antes do fim da sessão, mostra **Parcial**.

![Borderô](../imagens/manuais/PRODUTOR-107-bordero.png)

## 6. Kits e cupons de kit

O kit é um pacote vendido antes, que dá cupons de desconto para os ingressos. O kit **não reserva lugar**.

Exemplo do **Kit Expressar** (R$ 250,00): 1 cupom de 100% para 5 ingressos + 1 cupom de 20% (ou "a definir") para 10 ingressos.

```mermaid
flowchart LR
  A[Cadastrar kit] --> B[Venda de kits aberta]
  B --> C[Cliente paga o kit]
  C --> D[Cupons gerados e enviados por e-mail]
  D --> E[Venda de ingressos aberta]
  E --> F[Cliente usa o cupom na compra]
```

1. Aba **Kits e cupons › + Novo kit**: 1. Dados do kit → 2. Cupons → 3. Validade. `Usar o modelo Expressar` preenche o exemplo. O selo **Público** marca a descrição, que aparece na página do evento. Em cada cupom: **Quantidade** (quantos ingressos ele desconta; 0 ou vazio = ilimitado), **Tipo de desconto** (Percentual, Valor ou A definir) e o desconto, que some no "a definir"; a lixeira remove o cupom. O **Desconto máximo por kit** mostra a conta de cada cupom (por exemplo, "Cupom 1: 100% de R$ 50,00 × 5 = R$ 250,00"); com um cupom a definir ou ilimitado não há valor máximo, e o resumo diz qual cupom impede a conta ("Não dá para calcular: Cupom 2 sem desconto definido"). As datas da venda e do uso só aparecem com **Datas próprias** e **Definir início e/ou fim**. A venda do kit vai no máximo até a última sessão do evento. O **Resumo do kit** ao lado e o valor pago por uso de cada cupom mudam enquanto você digita; nada é gravado até Salvar kit.
2. `Revisar kit` mostra a revisão antes de `Salvar kit`; nada é gravado antes. No celular, o preço e `Revisar kit` ficam numa barra no pé da tela.
3. Com desconto **a definir**, a venda de ingressos não abre até você clicar em `Resolver pendência` e escolher o percentual. Os titulares recebem um e-mail.

![Novo kit](../imagens/manuais/PRODUTOR-53-kit-formulario.png)

![Kits do evento](../imagens/manuais/PRODUTOR-54-kits-do-evento.png)

Outras ações em `Mais ações`: Pausar, Retomar, Duplicar e **Emitir sem cobrança** (cria o kit por R$ 0,00 para uma conta de comprador).

**Cupom de kit vazado**: `Buscar cupom de kit` encontra o código; `Regerar` com motivo finaliza o código antigo e manda ao titular um novo com os usos restantes.

![Regerar cupom](../imagens/manuais/PRODUTOR-110-regerar-cupom.png)

> Com vendas, só o nome do kit muda: o resto aparece como consulta, no resumo ao lado.

## 7. Cupons de desconto

`Cupons` lista os cupons promocionais. `Novo cupom` pede os eventos, o código, o desconto e **Vale para**.

| Tipo | Exemplo |
|---|---|
| % por ingresso | MOSTRA20: 20% só na Inteira |
| R$ por ingresso | R$ 10,00 em cada ingresso |
| R$ por pedido | FAMILIA30: R$ 30,00 por pedido a partir de 3 ingressos |
| Ingresso gratuito | 100% |

O campo do desconto mostra a unidade do tipo escolhido, por exemplo **Desconto (R$ por pedido)**, e some no Ingresso gratuito.

Em `Mais opções`: **Validade**, **Limites** (total, por CPF, mínimo e máximo no pedido) e os tipos de ingresso. As faixas ("100% nos 2 primeiros usos, depois 20%", até 3) ficam em **Faixas de desconto**, que abre quando você clica.

![Novo cupom](../imagens/manuais/PRODUTOR-69-cupom-novo.png)

Salvo, o quadro **Divulgar** tem `Copiar código` e `Copiar link` (o link abre a página já com o cupom).

![Cupom salvo](../imagens/manuais/PRODUTOR-70-cupom-salvo.png)

`Gerar em massa` cria um lote de códigos únicos (até 10.000) para sorteios, cada um com 1 uso, com CSV. `Cupons › Desempenho` mostra usos pagos, receita e desconto por cupom.

## 8. Cortesias

Aba **Kits e cupons › Cortesias**: com o nome e o e-mail do convidado, `Emitir e enviar` cria um cupom gratuito, nominal e de uso único, e manda o e-mail com o link. Só a conta com aquele e-mail usa. A cortesia não reserva lugar.

![Cortesias](../imagens/manuais/PRODUTOR-45-cortesias.png)

## 9. Participantes

Aba **Participantes**: um por ingresso, com situação (Pago, Aguardando, Cancelado, Presente) e origem (Venda, Kit, Cortesia). Busque por nome, e-mail, CPF ou pedido. `Reenviar` manda o ingresso de novo; `Exportar CSV` abre no Excel; o botão diz quantos participantes vão no arquivo e se é uma sessão só ou todas, com ou sem filtros. No seletor de sessão, **em reserva** conta os lugares presos em carrinho ou Pix ainda não pago.

![Participantes](../imagens/manuais/PRODUTOR-44-participantes.png)

Para corrigir o nome de um participante ou reenviar cupons, use `Cadastros › Clientes e pedidos` (veja o [manual do Financeiro](financeiro.md#6-clientes-e-pedidos)).

## 10. Portaria do evento

Aba **Equipe e entradas**. No alto, **Operar portaria** abre a tela de check-in neste aparelho:

1. Adicione as pessoas com perfil **Portaria** (e, se quiser, o portão). O acesso vale até 24 h depois da última sessão.
2. No dia, acompanhe a entrada por sessão (válidos, presentes, faltam) e as ocorrências.
3. No fim da aba, o QR e o link da tela de check-in para os celulares.

![Portaria do evento](../imagens/manuais/PRODUTOR-46-portaria.png)

- `Desfazer entrada` corrige um check-in feito por engano, com motivo.
- `Relatório de check-in` mostra comparecimento, horário de pico e recusas, com CSV.

Você também pode fazer o check-in (menu **Portaria**) e vender na porta (menu **Bilheteria**). Veja os manuais da [Portaria](portaria.md) e da [Bilheteria](bilheteria.md).

## 11. E-mails

- `Cadastros › Modelos de e-mail`: edite os textos com as variáveis (`{nome}`, `{evento}`, `{sessao}`…), `Pré-visualizar` e `Enviar teste para mim`. `Restaurar texto padrão` desfaz, depois de confirmar. Variável errada aparece com o lugar (assunto ou linha do texto).
- `Log de envios`, na tela de Modelos de e-mail: cada envio por destinatário, com a situação.
- No evento, `Configurar evento › E-mails automáticos`: lembretes X dias ou horas antes da sessão, após a compra ou depois do fim.

![Editar modelo de e-mail](../imagens/manuais/PRODUTOR-101-editar-modelo-de-email.png)

![E-mails automáticos do evento](../imagens/manuais/PRODUTOR-103-emails-automaticos.png)

## 12. Adiar, cancelar e encerrar

`Configurar evento › Status e histórico` mostra o status e as mudanças permitidas (Encerrar vendas, Reabrir vendas, Marcar como realizado). O sistema marca como Realizado 12 h depois da última sessão.

- **Adiar**: nova data por sessão, motivo e prazo de reembolso (15, 30 ou 60 dias). Todos são avisados por e-mail e os ingressos continuam valendo.
- **Cancelar**: digite o nome do evento para confirmar. As vendas fecham, os pagos são reembolsados (Pix na hora; cartão na fila do Financeiro) e todos recebem o e-mail.

![Adiar evento](../imagens/manuais/PRODUTOR-87-adiar-evento.png)

![Cancelar evento](../imagens/manuais/PRODUTOR-88-cancelar-evento.png)

> Cancelar não tem volta. Confira o evento antes de digitar o nome.

## 13. Incentivo à cultura

Aba **Incentivo** (para eventos com Lei Rouanet ou outra lei):

- marque o evento com a regra, o número do projeto, o proponente e os patrocinadores;
- acompanhe o **plano de distribuição por cotas** (meta, realizado e avisos);
- emita **cortesias para entidades** (escolas, ONGs), com link para elas;
- registre **ações formativas** com inscrição e lista de presença;
- baixe o **relatório de democratização de acesso** para a prestação de contas.

![Aba Incentivo com o plano](../imagens/manuais/PRODUTOR-135-evento-incentivado-e-plano.png)

## 14. Locais, duplicar e modelos

- `Cadastros › Locais`: endereço pelo CEP, capacidade máxima (a do alvará) e informações para o público. Local em uso só é inativado.
- `Mais ações › Duplicar evento`: nova edição em rascunho, sem datas nem vendas.
- `Mais ações › Salvar como modelo` e `Meus eventos › Criar a partir de modelo`.

![Novo local pelo CEP](../imagens/manuais/PRODUTOR-39-local-pelo-cep.png)

## 15. Boas práticas

- Publique como **Só por link** para mostrar a página a poucas pessoas antes de abrir ao público.
- Teste a compra com um cupom de 100% antes de divulgar.
- Feche a venda de ingressos pelo painel se algo estiver errado: as compras pagas continuam valendo.
- Monte a equipe da portaria pelo menos um dia antes da sessão.
- Dúvidas comuns: [FAQ](faq.md#produtor).
