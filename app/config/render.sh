#!/bin/sh
# Início do serviço web no Render (homologação, plano grátis): o plano não tem worker nem cron, então o
# worker e o beat do Celery rodam neste mesmo contêiner, ao lado do gunicorn. Se o Celery cair, volta
# sozinho em 5 s. Quando o serviço dorme (15 min sem acesso), os agendamentos param até o próximo acesso.
set -e
# Supabase compartilhado: cria o schema deste sistema (gestao_shows) antes de migrar e protege as tabelas depois.
python manage.py preparar_banco
python manage.py migrate --noinput
python manage.py preparar_banco --rls
python manage.py preparar_storage || echo "Aviso: o bucket do Storage não foi conferido; envios de arquivo podem falhar."
python manage.py revisar_equipe || true
(
  while true; do
    # pool solo: as tarefas rodam no próprio processo do worker (um processo a menos nos 512 MB).
    celery -A config worker -B -l info --pool solo \
      --schedule "${CELERY_BEAT_SCHEDULE_FILENAME:-/tmp/celerybeat-schedule}" || true
    sleep 5
  done
) &
exec gunicorn config.wsgi -c config/gunicorn.py
