#!/usr/bin/env bash
# shellcheck source-path=SCRIPTDIR
# Restaura um backup. APAGA o banco atual (e a mídia, se informada).
# Uso: ./restaurar.sh /var/backups/gestao-shows/banco-AAAAMMDD-HHMMSS.dump [midia-AAAAMMDD-HHMMSS.tar.gz]
set -euo pipefail
cd "$(dirname "$0")"
. ./comum.sh
exige_env

BANCO="${1:?informe o arquivo banco-*.dump}"
MIDIA="${2:-}"
[ -f "$BANCO" ] || { echo "Não achei $BANCO" >&2; exit 1; }
[ -z "$MIDIA" ] || [ -f "$MIDIA" ] || { echo "Não achei $MIDIA" >&2; exit 1; }

read -r -p "Isto substitui o banco de produção por $BANCO. Digite RESTAURAR para seguir: " ok
[ "$ok" = "RESTAURAR" ] || { echo "Nada feito."; exit 1; }

docker compose stop caddy web worker beat
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner' < "$BANCO"
if [ -n "$MIDIA" ]; then
  docker compose run --rm --no-deps -T --entrypoint sh web -c 'find /app/media -mindepth 1 -delete && tar -C /app/media -xzf -' < "$MIDIA"
fi
docker compose up -d --wait
echo "Restaurado de $BANCO${MIDIA:+ e $MIDIA}."
