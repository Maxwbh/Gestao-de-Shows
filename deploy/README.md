# Produção numa VPS

Decisão do usuário de 19/12/2026: a aplicação roda numa VPS com Docker, e os erros vão para o Sentry. Todos os comandos rodam no servidor. Antes da produção, faça a [homologação](../docs/planejamento/homologacao.md) com o sandbox do banco: no Render grátis com o Supabase ([render.md](render.md)) ou numa VPS igual.

| Peça | O que faz |
|---|---|
| [docker-compose.yml](docker-compose.yml) | Caddy, web (gunicorn), worker e beat do Celery, PostgreSQL 16 e Redis. Só o Caddy abre portas (80 e 443). |
| [Caddyfile](Caddyfile) | HTTPS automático (Let's Encrypt), compressão e mídia pública. |
| [deploy.sh](deploy.sh) | Publica uma versão: código, imagem, backup, `check --deploy`, migrações e reinício. |
| [backup.sh](backup.sh) | Cópia do banco e da mídia, com prazo de guarda. Roda todo dia pelo cron. |
| [restaurar.sh](restaurar.sh) | Volta um backup. Apaga o banco atual. |
| [.env.exemplo](.env.exemplo) | Variáveis de produção. O `.env` fica só no servidor. |

## O que o servidor precisa

- Ubuntu 24.04 LTS (ou outra distribuição com Docker).
- Sugestão para começar: 2 vCPU, 4 GB de RAM e 40 GB de disco. O tamanho certo depende do volume de vendas; acompanhe o uso de memória nas primeiras vendas.
- Um domínio (ex.: `ingressos.expressar.com.br`) com registro **A** (e **AAAA**, se houver IPv6) apontando para o IP da VPS.
- Uma conta SMTP para os e-mails, com SPF, DKIM e DMARC no domínio do remetente.

## Primeira instalação

1. Instale o Docker e libere só SSH, HTTP e HTTPS:

   ```bash
   curl -fsSL https://get.docker.com | sh
   ```

   ```bash
   ufw allow OpenSSH && ufw allow 80,443/tcp && ufw allow 443/udp && ufw enable
   ```

2. Baixe o projeto:

   ```bash
   git clone https://github.com/Maxwbh/Gestao-de-Shows.git /opt/gestao-shows
   ```

3. Crie o `.env` e gere as chaves:

   ```bash
   cd /opt/gestao-shows/deploy && cp .env.exemplo .env && chmod 600 .env
   ```

   ```bash
   python3 -c "import secrets; print('DJANGO_SECRET_KEY=' + secrets.token_urlsafe(50))"
   ```

   ```bash
   python3 -c "import base64, os; print('DJANGO_CHAVES_CIFRA=' + base64.urlsafe_b64encode(os.urandom(32)).decode())"
   ```

   ```bash
   python3 -c "import secrets; print('PGPASSWORD=' + secrets.token_urlsafe(24))"
   ```

   Cole os valores no `.env` e preencha domínio, e-mail e SMTP. Guarde `DJANGO_CHAVES_CIFRA` também fora do servidor: sem ela, o token da Cobranca-API salvo no banco não abre.

4. Publique:

   ```bash
   ./deploy.sh main
   ```

   O Caddy pede o certificado na primeira visita ao domínio; o DNS já precisa estar apontando para a VPS.

5. Crie o primeiro administrador:

   ```bash
   docker compose run --rm web python manage.py createsuperuser
   ```

6. Agende o backup diário (às 3h17):

   ```bash
   (crontab -l 2>/dev/null; echo "17 3 * * * /opt/gestao-shows/deploy/backup.sh >> /var/log/gestao-shows-backup.log 2>&1") | crontab -
   ```

7. Cadastre no gateway da Cobranca-API o endereço dos avisos: `https://SEU-DOMINIO/pagamentos/aviso/pix/`, com o mesmo segredo de `COBRANCA_AVISO_SEGREDO`.

## Atualizar

```bash
/opt/gestao-shows/deploy/deploy.sh main
```

O script faz backup antes das migrações e só reinicia quando a versão nova responde no `/saude/`. A versão no ar fica em `VERSAO` no `.env`. Antes de cada versão, siga o [roteiro de publicação](../docs/planejamento/publicacao.md).

## Voltar à versão anterior

As imagens das versões anteriores ficam no servidor (`docker images gestao-shows`). Se a versão nova não mudou o banco, troque `VERSAO` no `.env` pela anterior e reinicie:

```bash
docker compose up -d --wait
```

Se ela migrou o banco, volte também o backup feito pelo `deploy.sh` antes da migração (abaixo).

## Backup e restauração

- `backup.sh` grava `banco-AAAAMMDD-HHMMSS.dump` e `midia-AAAAMMDD-HHMMSS.tar.gz` em `BACKUP_DIR`, confere os dois arquivos e apaga os que passaram de `BACKUP_DIAS`.
- Para guardar cópia fora da VPS (recomendado), instale e configure o [rclone](https://rclone.org/) e preencha `BACKUP_RCLONE` (ex.: `b2:gestao-shows-backup`).
- Para restaurar (pede confirmação digitando RESTAURAR):

  ```bash
  ./restaurar.sh /var/backups/gestao-shows/banco-20261219-031700.dump /var/backups/gestao-shows/midia-20261219-031700.tar.gz
  ```

Teste a restauração de vez em quando: backup que nunca foi restaurado não é garantia.

## Mídia

O Caddy serve só as pastas públicas (`eventos`, `incentivo`, `locais`, `produtora`). Comprovantes de reembolso, PDFs de ingresso e exportações da LGPD só saem pelas telas, com login. Um teste (`tests/test_producao.py`) falha se um campo de arquivo novo não for classificado como público ou privado.

## Erros e logs

- **Sentry:** crie um projeto Django no [Sentry](https://sentry.io/) e cole o DSN em `SENTRY_DSN`. Web e worker enviam os erros com a versão no ar. Nada que identifique o comprador é enviado: usuário, cookies, cabeçalhos, corpo, parâmetros da URL, variáveis locais e valores das consultas ficam de fora.
- **Logs:** sem IP e sem query string. Cada contêiner guarda até 5 arquivos de 10 MB.

  ```bash
  docker compose logs -f --tail 100 web worker
  ```

- **Monitor externo:** ainda em aberto. Qualquer serviço que consulte `https://SEU-DOMINIO/saude/` a cada minuto serve; ele responde 200 quando o banco responde.

## Comandos úteis

Todos a partir de `/opt/gestao-shows/deploy`.

| Para | Comando |
|---|---|
| Ver os serviços | `docker compose ps` |
| Abrir o shell do Django | `docker compose exec web python manage.py shell` |
| Reiniciar só o worker | `docker compose restart worker beat` |
| Trocar a chave de cifra | `docker compose exec web python manage.py recifrar_segredos` (veja o `.env.exemplo` da raiz) |
