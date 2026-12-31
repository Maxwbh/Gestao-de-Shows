# Atalhos do ambiente local (Docker Compose).
.PHONY: up down test lint migrations shell

RUN = docker compose run --rm

up:
	docker compose up --build

down:
	docker compose down

test:
	$(RUN) -e DJANGO_SETTINGS_MODULE=config.settings.test web python manage.py test

lint:
	$(RUN) web sh -c "pip install -q ruff==0.17.6 && ruff check ."

migrations:
	$(RUN) web python manage.py makemigrations

shell:
	$(RUN) web python manage.py shell
