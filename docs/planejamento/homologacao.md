# Roteiro de homologação

A homologação confere, num servidor igual ao de produção e com o **sandbox do banco**, o que os testes automáticos não alcançam: banco de verdade, e-mail de verdade, celular na portaria e as tarefas agendadas. Não há desenvolvimento nesta etapa (usuário, 21/12/2026); um problema encontrado vira correção pontual, com teste, antes de seguir.

**Pronta quando:** um pedido com duas sessões e cupom é pago no sandbox e o QR chega por e-mail; o cartão e o Pix Automático passam no sandbox; aviso repetido, disputa pela última vaga e reprocessamento da entrega se comportam como abaixo; e todos os casos estão marcados como **Ok** na tabela de resultados.

## 1. Antes de começar

Dependem das [decisões em aberto](roadmap.md#decisões-em-aberto), que são configuração:

| Precisa | Quem | Situação |
|---|---|---|
| Cobranca-API hospedada e com o tenant da Expressar | TI | Em aberto |
| Acesso ao sandbox do C6 (convênio, certificado `.crt` + `.key` ou `.pfx`) | Expressar com o banco | Em aberto |
| Domínio do remetente com SPF, DKIM e DMARC (remetente confirmado na Brevo) | TI | Em aberto |
| Contas grátis no Render, no Supabase (projeto compartilhado, schema `gestao_shows`) e na Brevo ([guia](../../deploy/render.md)) | TI | Em aberto |
| Projeto no Sentry | TI | Em aberto |
| Celular Android e iPhone para a portaria e para o comprador | Expressar | — |

Use **só dados fictícios** e e-mails da equipe. O comando `dados_demo` não roda fora do desenvolvimento; na homologação, use o `base_homologacao` ([seção 2](#2-montar-o-ambiente)).

## 2. Montar o ambiente

Decisão do usuário de 22/12/2026: a homologação roda no **Render grátis**, com banco e arquivos no **Supabase** e e-mails pela **API da Brevo**. O passo a passo, os limites do plano grátis e como lidamos com eles estão em [deploy/render.md](../../deploy/render.md). O projeto do Supabase é compartilhado com outros sistemas (ajuste de 31/12/2026): este fica isolado no schema `gestao_shows` e no bucket `gestao-shows`, como os demais. Em resumo:

- o [`render.yaml`](../../render.yaml) cria o serviço web (com o Celery no mesmo contêiner) e a fila no Key Value;
- `AMBIENTE=homologacao` libera o comando da base de teste, e o Sentry usa o mesmo nome;
- `COBRANCA_API=on`, com `COBRANCA_API_URL`, `COBRANCA_TENANT_ID`, `COBRANCA_CHAVE_PIX` e `COBRANCA_AVISO_SEGREDO` do sandbox;
- chaves próprias (`DJANGO_SECRET_KEY`, `DJANGO_CHAVES_CIFRA` e a senha do Supabase): nunca as mesmas da produção.

No gateway da Cobranca-API, cadastre `https://ENDERECO/pagamentos/aviso/pix/` com o mesmo segredo. O serviço grátis dorme após 15 min sem acesso: faça os casos no horário do workflow `manter-hml.yml` (seg. a sex., 8h às 19h) ou acorde o site antes.

Uma VPS igual à de produção ([deploy](../../deploy/README.md)) continua servindo para a homologação, se for preciso conferir o Caddy, o backup ou o desempenho com a mesma máquina.

### Base de teste

Com o banco vazio, crie a equipe e o Festival Expressar (dados fictícios):

No Render, rode do seu computador com a `DATABASE_URL` do Supabase ([deploy/render.md, seção 4](../../deploy/render.md#4-base-de-teste)). Numa VPS:

```bash
docker compose exec web python manage.py base_homologacao --admin=EMAIL --produtor=EMAIL --financeiro=EMAIL --portaria=EMAIL --bilheteria=EMAIL
```

- Cria um usuário por perfil, com **senha aleatória mostrada só uma vez** (anote; um e-mail que já existe mantém a senha).
- Cria a produtora, os locais UNIFEMM e Sede, os textos legais e o **Festival Expressar — Além da Terra do Nunca**, publicado, com duas sessões daqui a 45 e 46 dias, ingressos Inteira e Meia, um ingresso oculto, um cupom e o **Kit Expressar**. A venda de kits e de ingressos fica aberta.
- Não cria pedidos nem pagamentos: esses vêm dos casos, pelo sandbox.
- Só roda com `AMBIENTE=homologacao` e com o banco sem eventos. Na produção, recusa.
- Falta a conta de recebimento (caso B3). Com a base criada, os casos B1 e B5 já estão feitos (confira os menus de cada perfil).

## 3. Casos

Marque cada caso na [tabela de resultados](#4-resultados). "Painel" é a área da produtora; "comprador" é uma conta criada pelo site.

### A. Servidor

| # | Caso | Como | Esperado |
|---|---|---|---|
| A1 | No ar com HTTPS | Abrir o subdomínio | Cadeado válido; `/saude/` responde 200 |
| A2 | Checagem de produção | `docker compose exec web python manage.py check --deploy` | Sem avisos |
| A3 | Mídia privada | Abrir `https://SUBDOMINIO/media/ingressos/` e `/media/reembolsos/` | Não abre (só pelas telas, com login) |
| A4 | Backup e restauração | Rodar `backup.sh`, depois `restaurar.sh` com os arquivos gerados | Sistema volta igual; pedidos e imagens no lugar |
| A5 | Sentry | `docker compose exec web python manage.py shell -c "import sentry_sdk; sentry_sdk.capture_message('teste homologacao')"` | Mensagem no Sentry, ambiente `homologacao`, sem dados pessoais |
| A6 | Tarefas agendadas | `docker compose ps` | web, worker, beat, db, redis e caddy rodando |

### B. Configuração

| # | Caso | Como | Esperado |
|---|---|---|---|
| B1 | Administrador | `base_homologacao` (ou `createsuperuser`) e entrar no painel | Painel abre |
| B2 | Produtora | Cadastros › Produtora: razão social, CNPJ (busca), logo | Dados na página do evento e no rodapé dos e-mails |
| B3 | Conta de recebimento | Ambiente **Sandbox**, banco C6, credenciais, token; `Testar conexão` | Situação **Conectada**; cartão e Pix ligados para ingressos e kits |
| B4 | Regras de venda e textos | Conferir reserva (5 min), prazo do Pix (15 min), termos e política publicados | Valores na tela do comprador |
| B5 | Equipe | Convidar Produtor, Financeiro, Portaria e Bilheteria com e-mails da equipe | Convites chegam; cada perfil vê só o seu menu |

### C. E-mail

| # | Caso | Como | Esperado |
|---|---|---|---|
| C1 | Entrega | Criar conta de comprador com Gmail e Outlook | Confirmação chega na caixa de entrada, não no spam |
| C2 | Autenticação | No Gmail, "Mostrar original" | SPF, DKIM e DMARC **PASS** |
| C3 | Modelos | Cadastros › E-mails: `Enviar teste para mim` em alguns modelos | Chegam com a identidade da produtora |

### D. Evento e venda de ingressos

| # | Caso | Como | Esperado |
|---|---|---|---|
| D1 | Criar evento | Assistente: nome, 2 sessões, Inteira e Meia, imagens, cupom de lançamento | Revisão sem pendências |
| D2 | Publicar e abrir venda | Publicar e abrir a venda de ingressos | Página pública com sessões, preços e cupom |
| D3 | **Pedido com Pix (critério)** | Comprador: ingressos nas 2 sessões, cupom, participantes, Pix; pagar no app do sandbox | Pedido **Confirmado** em segundos; e-mail com os ingressos e o QR; PDF e "Meus ingressos" ok |
| D4 | Carteira e agenda | No celular: adicionar à carteira e ao calendário | Ingresso na carteira; evento no calendário no horário do evento |
| D5 | Pix vencido | Gerar Pix e não pagar | Após 15 min, **Expirado**; lugares de volta; e-mail de Pix expirado uma vez |
| D6 | Pago depois de vencer | Pagar no sandbox um Pix já expirado, se o banco permitir | Pedido em **Pago após expirar**, na fila do Financeiro; sem ingresso emitido |
| D7 | Ingresso oculto | Ingresso oculto e link com código | Só aparece com o link |

### E. Cartão (C6)

| # | Caso | Como | Esperado |
|---|---|---|---|
| E1 | À vista | Pagar 1x no link do sandbox | Confirmado; ingressos emitidos |
| E2 | Parcelado | Parcelas acima do "sem juros" | Valor do link = total + acréscimo mostrado no site (decisão 6: parcelas fixas e `juros_por=loja`) |
| E3 | Recusado | Cartão de teste recusado | Pedido segue aguardando; pode tentar de novo ou trocar para Pix |

### F. Kits e Pix Automático

| # | Caso | Como | Esperado |
|---|---|---|---|
| F1 | Kit com Pix | Kit à venda, comprar e pagar | Cupons do kit no e-mail e em "Meus kits" |
| F2 | Pix Automático | Kit parcelado: autorizar no app do sandbox e pagar a 1ª parcela | Recorrência ativa; próximas parcelas agendadas |
| F3 | Parcela em atraso | Deixar uma parcela sem pagar no sandbox | E-mail de parcela em atraso; cupons suspensos até pagar |
| F4 | Usar o cupom do kit | Com a venda de ingressos aberta, `Usar cupom` | Ingresso com o desconto do kit |

### G. Portaria e bilheteria

| # | Caso | Como | Esperado |
|---|---|---|---|
| G1 | Check-in por QR | Celular da Portaria lê o QR do D3 | **Entrada confirmada** |
| G2 | Repetido | Ler o mesmo QR de novo e em outro celular | **Já utilizado**, com hora e leitor |
| G3 | Meia | Ler uma Meia | Pede a conferência do documento |
| G4 | Sem conexão | Desligar o Wi-Fi e ler | "Sem conexão · entrada não confirmada" |
| G5 | Desfazer | Produtor desfaz uma entrada com motivo | Ingresso volta a válido; histórico |
| G6 | Bilheteria | Perfil Bilheteria vende em dinheiro | Entrada já feita; valores em Financeiro › Recebimentos |

### H. Financeiro

| # | Caso | Como | Esperado |
|---|---|---|---|
| H1 | Reembolso Pix | Comprador cancela dentro de 7 dias | Pix devolvido pelo sandbox; lugar de volta; e-mail |
| H2 | Reembolso cartão | Cancelar um pedido pago no cartão | Fica **Fazer no banco**; concluir com comprovante |
| H3 | Conciliação | Financeiro › Conciliação do dia | Pedidos batem com o banco; nenhuma divergência |
| H4 | Chargeback | Registrar à mão um chargeback do E1 | Pedido e ingressos bloqueados; e-mail; resultado registrado |
| H5 | Painel | Painel do evento | Vendidos, valor pago, reembolsos e check-ins conferem com o que foi feito |

### I. Robustez (critério do marco)

| # | Caso | Como | Esperado |
|---|---|---|---|
| I1 | Aviso repetido | Reenviar no gateway o aviso do D3 | Processado uma vez só; sem e-mail ou ingresso a mais |
| I2 | Última vaga | Sessão com 1 lugar; dois compradores clicam em `Continuar` ao mesmo tempo | Um reserva; o outro vê que não há lugar |
| I3 | Reprocessar a entrega | Parar o worker (`docker compose stop worker`), pagar um pedido, subir o worker. No Render o worker não para à parte: logo depois de pagar, **Manual Deploy › Restart service** | Em até 5 min os ingressos são emitidos e o e-mail sai |
| I4 | Clique duplo | Clicar duas vezes em `Continuar` e em `Pagar` o kit | Um pedido só |
| I5 | Deploy com venda aberta | Rodar `deploy.sh main` (no Render, **Manual Deploy › Deploy latest commit**) durante uma compra | Compra continua; nenhuma perda |

### J. Agendamentos

| # | Caso | Como | Esperado |
|---|---|---|---|
| J1 | Publicação agendada | Agendar a publicação para daqui a 5 min | Publica sozinho |
| J2 | Venda agendada | Abertura da venda por data | Abre no horário |
| J3 | E-mail agendado | Comunicação "1 dia antes" com sessão no dia seguinte | Um e-mail por ingresso, uma vez |
| J4 | Evento realizado | Sessão no passado | Evento vira **Realizado** em até 1 h |

## 4. Resultados

Preencha a [planilha de homologação](https://claude.ai/artifact/292WeVpiW76JPodA4pRd7g): tem os 48 casos, a Situação em lista (Não testado / Ok / Falhou), os 7 critérios do marco e o resumo "Pronta para produção". Ela é privada; compartilhe com quem vai testar pelo botão de compartilhar. Sem acesso a ela, copie a tabela abaixo, preencha e guarde junto com a data e a versão (`VERSAO` no `.env`).

| Caso | Situação (Ok / Falhou / Não testado) | Data | Quem | Observação |
|---|---|---|---|---|
| A1 a A6 | | | | |
| B1 a B5 | | | | |
| C1 a C3 | | | | |
| D1 a D7 | | | | |
| E1 a E3 | | | | |
| F1 a F4 | | | | |
| G1 a G6 | | | | |
| H1 a H5 | | | | |
| I1 a I5 | | | | |
| J1 a J4 | | | | |

Um caso que falhou vira uma issue com os passos, o esperado e o que aconteceu (sem dados pessoais).

## 5. Da homologação para a produção

- Nova VPS (ou banco novo), com `.env` e chaves próprios; nada da homologação vai para a produção.
- Conta de recebimento no ambiente **Produção**, com as credenciais de produção do C6, e `Testar conexão`.
- Endereço dos avisos de produção cadastrado no gateway.
- `AMBIENTE=producao` (o comando da base de teste para de rodar; o Sentry segue o mesmo nome), monitor externo do `/saude/` ligado e backup diário com cópia fora da VPS.
- Um pedido real de valor baixo, pago e reembolsado, antes de abrir a venda ao público.
