#!/usr/bin/env bash
# shellcheck source-path=SCRIPTDIR
# Publica uma versão: baixa o código, reconstrói a imagem, faz backup, migra o banco e reinicia.
# Uso: ./deploy.sh [branch ou tag]   (padrão: main)
set -euo pipefail

# Tudo dentro de main: o git checkout troca este arquivo e o bash já terá lido o script inteiro.
main() {
  cd "$(dirname "$0")"
  . ./comum.sh
  exige_env

  local ref="${1:-main}"
  git fetch --quiet origin "$ref"
  git checkout --quiet --detach FETCH_HEAD
  local anterior
  anterior="$(valor VERSAO)"
  VERSAO="$(git rev-parse --short HEAD)"
  export VERSAO
  echo "Versão $VERSAO ($ref)${anterior:+; no ar antes: $anterior}"

  docker compose build
  # Na 1ª subida ainda não há versão no .env; com ela, os comandos manuais usam a imagem no ar.
  docker compose up -d --wait db redis
  ./backup.sh
  docker compose run --rm --no-deps web python manage.py check --deploy --fail-level WARNING
  docker compose run --rm --no-deps web python manage.py migrate --noinput
  # Relatório da abrangência dos usuários (cadastro direto): só lista; corrigir com revisar_equipe --aplicar.
  docker compose run --rm --no-deps web python manage.py revisar_equipe
  docker compose up -d --remove-orphans --wait
  grava VERSAO "$VERSAO"
  docker image prune -f > /dev/null
  docker compose ps
  echo "No ar: versão $VERSAO."
}

main "$@"
exit
