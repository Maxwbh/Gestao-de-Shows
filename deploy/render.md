# Homologação no Render (plano grátis) com o Supabase

Decisão do usuário de 22/12/2026: a homologação roda no **Render grátis**, com o banco e os arquivos no **Supabase** e os e-mails pela **API da Brevo**. Ajuste de 31/12/2026: a conta tem um só projeto do Supabase, que outros sistemas também usam. Por isso, como esses sistemas, este fica num **schema próprio** (`gestao_shows`) e num **bucket próprio** (`gestao-shows`), sem tocar no `public` nem nos schemas dos outros. A produção continua na VPS ([README](README.md)). Use só dados fictícios.

| Peça | Onde | O que faz |
|---|---|---|
| Serviço web `gestao-shows-hml` | Render, Free, Docker | gunicorn, e o worker e o beat do Celery no mesmo contêiner ([`app/config/render.sh`](../app/config/render.sh)) |
| Key Value `gestao-shows-hml-fila` | Render, Free | Fila do Celery |
| Banco | Supabase (Postgres), schema **`gestao_shows`** | Pelo pooler em modo sessão (porta 5432); RLS ligado em todas as tabelas |
| Arquivos | Supabase Storage, bucket **privado** `gestao-shows` | Imagens, ingressos, comprovantes e exportações; só o servidor acessa |
| E-mail | Brevo (API HTTPS) | O Render grátis bloqueia SMTP |
| [`render.yaml`](../render.yaml) | Repositório | Blueprint com os dois serviços e as variáveis |
| [`manter-hml.yml`](../.github/workflows/manter-hml.yml) | GitHub Actions | Mantém o serviço acordado nos horários de teste |

## Limites do plano grátis

Conferidos na documentação do Render em 22/12/2026 ([free](https://render.com/docs/free), [key-value](https://render.com/docs/key-value)). Confira de novo antes de usar; esses limites mudam.

| Limite | Efeito na homologação | Como lidamos |
|---|---|---|
| Só web, Postgres e Key Value são grátis (sem worker nem cron) | O Celery não tem serviço próprio | Worker e beat rodam junto do gunicorn (`--pool solo`, ~290 MB em repouso dos 512 MB) |
| Dorme após 15 min sem acesso; acorda em ~1 min | Agendamentos param; o primeiro acesso demora | Workflow `manter-hml.yml` acessa `/saude/` a cada 14 min, seg. a sex., das 8h às 19h de Brasília |
| 750 h grátis por mês **por workspace** | Divididas com os outros serviços grátis do mesmo workspace | O workflow usa ~240 h/mês; fora do horário, o serviço dorme |
| Disco temporário (perde tudo ao reiniciar ou dormir) | Arquivos enviados sumiriam | Tudo vai para o Supabase Storage |
| SMTP bloqueado (portas 25, 465 e 587) | O e-mail comum não sai | API da Brevo (`BREVO_API_KEY`) |
| Key Value grátis sem persistência | Tarefas na fila se perdem num reinício | As tarefas que importam se refazem sozinhas (`retomar_emissoes`, `retomar_devolucoes_pix`) |

## 1. Supabase (projeto compartilhado, schema próprio)

O projeto do Supabase já existe e é usado por outros sistemas, cada um no seu schema. Este sistema segue o mesmo tratamento:

| Peça | Este sistema | Como é garantido |
|---|---|---|
| Tabelas | Schema `gestao_shows` (variável `DB_SCHEMA`) | `search_path=gestao_shows,extensions` no início de cada conexão e repetido logo depois de abri-la |
| Criação do schema | Antes do `migrate` | `python manage.py preparar_banco` (idempotente); recusa subir se a conexão não estiver no schema |
| API pública do Supabase | Fechada para as tabelas deste sistema | `preparar_banco --rls`, depois do `migrate`: RLS em todas as tabelas e sem acesso para `anon` e `authenticated` |
| Busca sem acento | Extensão `unaccent` no schema `extensions` | `preparar_banco` cria se faltar; se ela estiver no `public`, para e mostra o comando para movê-la |
| Arquivos | Bucket privado `gestao-shows` | `preparar_storage` |

1. Use a mesma região do projeto existente para o serviço do Render (troque `region` no `render.yaml` se não for Ohio). Guarde a senha do banco num cofre.
2. **Project Settings › Database › Connection string**: copie a de **Session pooler** (porta **5432**). Ela tem o formato `postgresql://postgres.PROJETO:SENHA@aws-0-us-east-2.pooler.supabase.com:5432/postgres`. Não acrescente `?options=`: o schema vem de `DB_SCHEMA`. A conexão direta usa IPv6, que o Render não alcança. O *Transaction pooler* (porta 6543) é **recusado** com schema isolado: nele cada comando pode ir para outra conexão, sem o `search_path`, e as tabelas cairiam no schema de outro sistema.
3. **Project Settings › API**: copie a **Project URL** (`SUPABASE_URL`) e a chave **secret** (ou `service_role`) (`SUPABASE_SERVICE_ROLE_KEY`). Essa chave abre todo o projeto, inclusive os dados e arquivos dos outros sistemas: só vai para o painel do Render, nunca para o código ou o chat. O código só a usa no bucket `gestao-shows`.
4. O bucket privado `gestao-shows` é criado na primeira subida (`preparar_storage`). Nada fica público no bucket: as imagens públicas saem pelo próprio site, em `/media/eventos/`, `/media/locais/`, `/media/produtora/` e `/media/incentivo/`. Ingressos, LGPD, reembolsos e prestação de contas nunca saem por `/media/`.

## 2. Brevo (e-mail)

1. Crie a conta, confirme um **remetente** (ex.: `naoresponda@SEU-DOMINIO`) e, se possível, autentique o domínio (SPF e DKIM) em *Senders, Domains & Dedicated IPs*.
2. Em *SMTP & API › API Keys*, gere uma chave (`BREVO_API_KEY`).

## 3. Render

1. No [Render](https://dashboard.render.com/), **New › Blueprint**, escolha este repositório e confirme o `render.yaml`. Ele cria o serviço web e o Key Value na região Ohio, com deploy da branch `planejamento` (troque no arquivo se a homologação for de outra branch).
2. Preencha as variáveis marcadas como *sync: false*:

   | Variável | Valor |
   |---|---|
   | `DJANGO_ALLOWED_HOSTS` | O endereço do serviço, ex.: `gestao-shows-hml.onrender.com` |
   | `SITE_URL` | `https://` + o mesmo endereço |
   | `DJANGO_CHAVES_CIFRA` | Gere como no [README](README.md#primeira-instalação); **nunca** a mesma da produção |
   | `DATABASE_URL` | A connection string do Session pooler (passo 1.2) |
   | `SUPABASE_URL` e `SUPABASE_SERVICE_ROLE_KEY` | Passo 1.3 |
   | `BREVO_API_KEY` e `DEFAULT_FROM_EMAIL` | Passo 2, ex.: `Expressar <naoresponda@SEU-DOMINIO>` |
   | `COBRANCA_API_URL`, `COBRANCA_TENANT_ID`, `COBRANCA_CHAVE_PIX`, `COBRANCA_AVISO_SEGREDO` | Gateway no sandbox ([homologação, seção 2](../docs/planejamento/homologacao.md#2-montar-o-ambiente)) |
   | `SENTRY_DSN` | Opcional; os erros saem com ambiente `homologacao` |

3. A cada deploy, o início do contêiner roda `preparar_banco`, `migrate`, `preparar_banco --rls`, `preparar_storage` e `revisar_equipe` (só relatório) e sobe o Celery e o gunicorn. Veja em **Logs**. O `/saude/` responde 200 quando o banco responde.
4. No gateway da Cobranca-API, cadastre `https://ENDERECO/pagamentos/aviso/pix/` com o mesmo `COBRANCA_AVISO_SEGREDO`. Se o serviço estiver dormindo, o primeiro aviso espera o serviço acordar (~1 min); faça os testes de pagamento no horário do workflow.

## 4. Base de teste

O comando roda **do seu computador**, com a mesma `DATABASE_URL` e as chaves do Supabase (a senha de cada pessoa aparece só uma vez, na sua tela, e não fica no log do Render):

```bash
cd app && docker build -t gestao-shows-hml .
```

```bash
docker run --rm -it -e DJANGO_SETTINGS_MODULE=config.settings.prod -e AMBIENTE=homologacao -e DJANGO_SECRET_KEY=qualquer -e DJANGO_ALLOWED_HOSTS=localhost -e SITE_URL=https://ENDERECO -e DATABASE_URL -e SUPABASE_URL -e SUPABASE_SERVICE_ROLE_KEY -e DJANGO_CHAVES_CIFRA gestao-shows-hml python manage.py base_homologacao --admin=EMAIL --produtor=EMAIL --financeiro=EMAIL --portaria=EMAIL --bilheteria=EMAIL
```

Antes, exporte no terminal `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` e `DJANGO_CHAVES_CIFRA` com os valores do painel (o `-e NOME` sem valor repassa a variável sem que ela apareça no histórico do comando). Depois, siga os casos da [homologação](../docs/planejamento/homologacao.md#3-casos).

## 5. Manter acordado

Em **Settings › Secrets and variables › Actions › Variables** do repositório no GitHub, crie `HML_URL` com o endereço do serviço (ex.: `https://gestao-shows-hml.onrender.com`). O workflow **Manter homologação ligada** passa a acessar `/saude/` a cada 14 min nos horários de teste; sem a variável, ele não faz nada. Para testar fora do horário, rode-o à mão (**Run workflow**) ou abra o site e espere ~1 min.

## Cuidados

- **Sem backup** no plano grátis do Render; o do Supabase depende do plano. A homologação não guarda nada que não possa ser recriado com `base_homologacao`.
- O Supabase pode **pausar** um projeto grátis parado por muitos dias; se o `/saude/` falhar com erro de banco, confira o projeto no painel e retome. A pausa vale para todos os sistemas do projeto.
- Para recomeçar a homologação do zero, apague só o schema deste sistema no SQL Editor (`DROP SCHEMA gestao_shows CASCADE;`) e faça um novo deploy. **Nunca** apague o `public` nem outro schema: são de outros sistemas.
- Projeto do Supabase só deste sistema (no futuro): defina `DB_SCHEMA=public` para voltar ao schema padrão.
- Na VPS de produção nada disso é usado: sem `DATABASE_URL`, `SUPABASE_*`, `MIDIA_PELO_DJANGO` e `BREVO_API_KEY`, o sistema volta ao Postgres local, ao disco, ao Caddy e ao SMTP.
