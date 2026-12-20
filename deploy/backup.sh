#!/usr/bin/env bash
# shellcheck source-path=SCRIPTDIR
# Cópia do banco (pg_dump) e da mídia, guardada por BACKUP_DIAS dias. Rode todo dia pelo cron.
set -euo pipefail
cd "$(dirname "$0")"
. ./comum.sh
exige_env
umask 077

DESTINO="$(valor BACKUP_DIR /var/backups/gestao-shows)"
DIAS="$(valor BACKUP_DIAS 14)"
REMOTO="$(valor BACKUP_RCLONE)"
mkdir -p "$DESTINO"

if [ -z "$(docker compose ps --status running -q db)" ]; then
  echo "Banco parado: nada a copiar."
  exit 0
fi

QUANDO="$(date +%Y%m%d-%H%M%S)"
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "$DESTINO/banco-$QUANDO.parcial"
mv "$DESTINO/banco-$QUANDO.parcial" "$DESTINO/banco-$QUANDO.dump"
docker compose run --rm --no-deps -T --entrypoint tar web -C /app/media -czf - . > "$DESTINO/midia-$QUANDO.parcial"
mv "$DESTINO/midia-$QUANDO.parcial" "$DESTINO/midia-$QUANDO.tar.gz"

find "$DESTINO" -maxdepth 1 \( -name 'banco-*.dump' -o -name 'midia-*.tar.gz' \) -mtime "+$DIAS" -delete
find "$DESTINO" -maxdepth 1 -name '*.parcial' -delete

if [ -n "$REMOTO" ]; then
  rclone copy "$DESTINO" "$REMOTO" --max-age 2d
fi
echo "Backup em $DESTINO: banco-$QUANDO.dump e midia-$QUANDO.tar.gz"
