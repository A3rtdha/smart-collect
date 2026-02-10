PYTHON ?= python
MANAGE = $(PYTHON) src/manage.py

.PHONY: run migrate makemigrations worker test superuser docker-up docker-down docker-logs

run:
	$(MANAGE) runserver 0.0.0.0:8000

migrate:
	$(MANAGE) migrate

makemigrations:
	$(MANAGE) makemigrations

worker:
	celery -A config worker --workdir ./src --loglevel=info

test:
	$(MANAGE) test

superuser:
	$(MANAGE) createsuperuser

docker-up:
	docker compose up --build

docker-down:
	docker compose down -v

docker-logs:
	docker compose logs -f

