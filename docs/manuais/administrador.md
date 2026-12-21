# Manual do Administrador

O Administrador configura o sistema e pode fazer tudo o que os outros perfis fazem. Este manual cobre o que só ele faz; montar eventos está no [manual do Produtor](produtor.md), e o dinheiro, no do [Financeiro](financeiro.md).

## Sumário

1. [Primeiro acesso](#1-primeiro-acesso)
2. [Fluxo da implantação](#2-fluxo-da-implantação)
3. [Produtora](#3-produtora)
4. [Conta de recebimento](#4-conta-de-recebimento)
5. [Equipe](#5-equipe)
6. [Regras de venda](#6-regras-de-venda)
7. [Políticas e textos](#7-políticas-e-textos)
8. [Regras de incentivo](#8-regras-de-incentivo)
9. [Carteira digital](#9-carteira-digital)
10. [Boas práticas](#10-boas-práticas)

## 1. Primeiro acesso

Entre em `/entrar/` com o e-mail e a senha. A sessão dura 8 horas. Depois de 5 senhas erradas, o login fica bloqueado por 15 minutos; use `Esqueci minha senha`, que manda um link válido por 1 hora.

![Entrar](../imagens/aplicacao/APP-01-entrar.png)

Você cai em **Meus eventos**. O menu lateral tem os grupos Eventos, Financeiro, Cadastros e **Configurações**, que só o Administrador vê.

![Meus eventos do Administrador](../imagens/aplicacao/APP-02-meus-eventos.png)

## 2. Fluxo da implantação

Na primeira vez, siga esta ordem. Sem a conta de recebimento conectada, nenhum evento pago abre a venda.

```mermaid
flowchart TD
  A[Produtora: razão social, CNPJ, contato] --> B[Conta de recebimento: banco, credenciais]
  B --> C{Testar conexão}
  C -->|Conectada| D[Regras de venda]
  C -->|Com erro| B
  D --> E[Políticas e textos publicados]
  E --> F[Equipe: convidar Produtor, Financeiro, Portaria, Bilheteria]
  F --> G[Produtor monta o primeiro evento]
```

## 3. Produtora

`Configurações › Produtora` guarda os dados que aparecem na página do evento, no borderô e no rodapé dos e-mails.

1. Digite o CNPJ e clique em `Buscar CNPJ`: a razão social e o endereço vêm da Receita Federal.
2. Confira o nome fantasia, o e-mail de contato e o **Telefone/WhatsApp**. Com um número válido (DDD + número), a página do evento mostra `Fale com a produtora pelo WhatsApp`.
3. Clique em `Salvar`. Cada gravação fica na auditoria.

Exemplo: CNPJ `12.345.678/0001-95`, nome fantasia "Expressar Sete Lagoas", telefone "(31) 99999-0000".

![Dados da produtora](../imagens/aplicacao/APP-40-produtora.png)

> Se a Receita disser que a situação não é ATIVA, a tela avisa. Confira com a contabilidade antes de seguir.

## 4. Conta de recebimento

`Configurações › Conta de recebimento` liga o banco que recebe o Pix e o cartão, direto na conta da produtora. Não há repasse nem taxa de conveniência.

1. Escolha o ambiente (**Sandbox** para testes, **Produção** para valer) e o banco (cartão só no C6).
2. Preencha agência, conta, convênio e chave Pix.
3. Informe as credenciais do banco: client ID, client secret e o certificado (`.crt` + `.key`, ou `.pfx` + senha). Elas vão uma única vez ao serviço de cobrança; depois, os campos ficam em branco.
4. Escolha os meios para **kits** e para **ingressos** (pelo menos um em cada). No cartão, defina as parcelas e o "sem juros até".
5. `Salvar` pede a sua senha.
6. Clique em `Testar conexão`: o sistema cria e cancela um Pix de R$ 0,01. A situação deve ficar **Conectada**.

![Conta de recebimento conectada](../imagens/aplicacao/APP-41-conta-de-recebimento.png)

O **Pix Automático** (parcelado, só para kits, no C6) é ligado aqui, na venda de kits, com 2 a 6 parcelas.

> Mudar banco, agência, conta, chave ou ambiente volta a conta para "Não testada". Teste de novo antes de abrir vendas. A 30 dias do vencimento do certificado, a tela avisa.

## 5. Equipe

`Configurações › Equipe` lista quem está na equipe e os convites pendentes.

![Equipe](../imagens/aplicacao/APP-73-equipe.png)

**Convidar**

1. `Convidar pessoa`: nome, e-mail e perfil.
2. Se quiser, marque os **eventos permitidos** (sem nenhum, a pessoa vê todos). A Portaria precisa de pelo menos um.
3. O e-mail leva um link de uso único, válido por **7 dias**. `Reenviar` gera um link novo; `Cancelar convite` desativa o link.

![Convidar pessoa](../imagens/aplicacao/APP-74-convidar.png)

A pessoa abre o link, cria a senha e entra direto na tela do seu perfil.

![Aceitar convite](../imagens/aplicacao/APP-76-aceitar-convite.png)

**Mudar ou suspender**

`Editar` troca o perfil e os eventos (vale no próximo clique) e tem `Suspender acesso` e `Reativar acesso`. Ninguém é excluído: suspender corta o acesso e mantém o histórico. O último Administrador ativo não pode ser suspenso.

![Editar acesso](../imagens/aplicacao/APP-75-membro-equipe.png)

Exemplo de equipe da Expressar:

| Pessoa | Perfil | Eventos |
|---|---|---|
| Paulo | Produtor | Todos |
| Fabiana | Financeiro | Todos |
| Eva e Bruno | Portaria | Festival Expressar |
| Caio | Bilheteria | Todos |

A equipe da portaria de cada evento é montada pelo Produtor, na aba Portaria do evento (veja o [manual do Produtor](produtor.md#10-portaria-do-evento)).

## 6. Regras de venda

`Configurações › Regras de venda` define os padrões de todos os eventos:

| Regra | Opções | Padrão |
|---|---|---|
| Reserva do carrinho | 5, 10, 15 ou 30 min | 5 min |
| Prazo para pagar (Pix e link do cartão) | 10, 15 ou 30 min | 15 min |
| Limite de ingressos por pedido | número | 6 |
| Arrependimento | mínimo de 7 dias (CDC) | 7 dias |
| Reembolso automático até | horas antes da sessão | 48 h |
| Correção de dados do participante | vezes e prazo | 1 vez, até 24 h antes |

Mudanças valem para os pedidos novos e vão para a auditoria.

![Regras de venda](../imagens/aplicacao/APP-94-regras-de-venda.png)

## 7. Políticas e textos

`Configurações › Políticas e textos` tem os Termos de Uso, a Política de Privacidade e a política padrão dos eventos, cada um com versões.

1. `Criar rascunho a partir da vigente`.
2. Edite e clique em `Pré-visualizar` para ler como o comprador vai ler.
3. `Publicar` pede a confirmação de substituir a versão vigente. A anterior fica no histórico.

A política precisa manter o arrependimento de 7 dias. O pedido guarda a versão aceita pelo comprador.

![Políticas e textos](../imagens/aplicacao/APP-95-politicas-e-textos.png)

![Publicar substitui a versão vigente](../imagens/aplicacao/APP-97-publicar-politica.png)

## 8. Regras de incentivo

`Configurações › Regras de incentivo` guarda as leis de incentivo à cultura. A **Lei Rouanet** vem pré-carregada: confira os valores com o texto oficial e envie as imagens das marcas obrigatórias. O evento incentivado guarda uma cópia da regra, então mudar a regra depois não muda o evento.

![Regra da Lei Rouanet](../imagens/aplicacao/APP-134-regra-lei-rouanet.png)

## 9. Carteira digital

`Configurações › Carteira digital` liga os botões `Adicionar à Carteira do Google` e `Adicionar à Apple Wallet` no ingresso. Informe as credenciais do Google (Issuer ID e JSON da conta de serviço) e da Apple (Pass Type ID, Team ID, certificado, chave e WWDR). As chaves ficam cifradas e não voltam para a tela. Sem credenciais, nada muda para o comprador.

![Carteira digital](../imagens/aplicacao/APP-119-carteira-digital.png)

## 10. Boas práticas

- Dê a cada pessoa o perfil mínimo para o trabalho dela. A Portaria não precisa ver o Financeiro.
- Quando alguém sai da equipe, suspenda o acesso no mesmo dia.
- Teste a conta de recebimento depois de qualquer mudança no banco.
- Leia a política na prévia antes de publicar: o comprador aceita exatamente aquele texto.
- Dúvidas comuns: [FAQ](faq.md#administrador).
