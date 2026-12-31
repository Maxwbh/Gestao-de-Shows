FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY requirements/ requirements/
RUN pip install -r requirements/base.txt

COPY . .
# A pasta media nasce do usuário app: o volume de mídia herda o dono na 1ª subida.
RUN DJANGO_SETTINGS_MODULE=config.settings.prod DJANGO_SECRET_KEY=build python manage.py collectstatic --noinput \
 && useradd --system --uid 1000 app && mkdir -p /app/media && chown -R app /app/media
USER app

# Versão no Sentry e no rodapé do log; o deploy passa o commit.
ARG VERSAO=""
ENV VERSAO=${VERSAO}

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=6s --start-period=20s --retries=3 CMD ["python", "config/saude.py"]
CMD ["gunicorn", "config.wsgi", "-c", "config/gunicorn.py"]
