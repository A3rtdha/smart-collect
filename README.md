# Payout Service (Django + DRF + Celery)

REST-сервис для управления заявками на выплату с асинхронной обработкой через Celery.

## Стек

- Python 3.10+
- Django 4.2
- Django REST Framework
- Celery + Redis
- PostgreSQL
- Docker / docker-compose

## Функциональность

- CRUD API для заявок на выплату:
  - `GET /api/payouts/`
  - `GET /api/payouts/{id}/`
  - `POST /api/payouts/`
  - `PATCH /api/payouts/{id}/`
  - `DELETE /api/payouts/{id}/`
- Валидация входных данных:
  - положительная сумма
  - базовая проверка валюты, реквизитов и имени получателя
  - запрет некорректных переходов статусов
- Асинхронная обработка заявки:
  - при создании заявки вызывается Celery-задача
  - задача имитирует обработку и выставляет итоговый статус
- Финтех-ориентированный подход:
  - явная модель статусов
  - ограничение переходов статусов
  - транзакционная обработка и `select_for_update` для защиты от гонок
  - идемпотентность фоновой обработки (финальные статусы не перезаписываются)

## Структура проекта

- `src/config` — настройки Django и Celery
- `src/payouts` — доменная логика заявок (модель, API, сервисы, задачи, тесты)
- `docker-compose.yml` — web + db + redis + worker
- `Makefile` — основные команды запуска

## Локальный запуск (без Docker)

1. Создать и активировать виртуальное окружение
2. Установить зависимости:

   ```bash
   pip install -r requirements.txt
   ```

3. Подготовить переменные окружения:

   ```bash
   cp env.example .env
   ```

4. Для локального упрощенного запуска можно использовать SQLite:

   ```bash
   set DATABASE_ENGINE=sqlite
   ```

5. Запустить миграции:

   ```bash
   python src/manage.py migrate
   ```

6. Запустить приложение:

   ```bash
   python src/manage.py runserver 0.0.0.0:8000
   ```

7. В отдельном терминале запустить Celery worker:

   ```bash
   celery -A config worker --workdir ./src --loglevel=info
   ```

## Запуск через Docker

1. Скопировать переменные:

   ```bash
   cp env.example .env
   ```

2. Поднять сервисы:

   ```bash
   docker compose up --build
   ```

Сервисы:
- Django API: `http://localhost:8000`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## Makefile команды

- `make run` — запуск Django
- `make migrate` — миграции
- `make worker` — запуск Celery worker
- `make test` — запуск тестов
- `make docker-up` — запуск через Docker
- `make docker-down` — остановка Docker окружения

## Тесты

Запуск:

```bash
python src/manage.py test
```

Минимально покрыто:
- успешное создание заявки
- проверка вызова Celery-задачи при создании (через mock)
- валидация отрицательной суммы

## Пример запроса на создание заявки

```bash
curl -X POST http://localhost:8000/api/payouts/ \
  -H "Content-Type: application/json" \
  -d '{
    "amount": "1500.00",
    "currency": "USD",
    "recipient_account": "40817810099910004312",
    "recipient_name": "Ivan Petrov",
    "description": "Monthly payout"
  }'
```

## Как я вижу деплой в production

Минимальный production-контур:

- Django API (gunicorn/uvicorn workers за Nginx/Load Balancer)
- Celery worker (отдельный deployment)
- Celery beat (если появятся периодические задачи)
- PostgreSQL (managed service или кластер)
- Redis/RabbitMQ (managed broker)
- централизованные логи и мониторинг (Sentry + Prometheus/Grafana)

Подход к запуску:

1. Сборка immutable Docker image.
2. Отдельные процессы для web и worker из одного образа.
3. Прогон миграций как отдельный step перед rollout.
4. Настройка health checks/readiness probes.
5. Безопасные секреты через vault/secret manager.
6. Ограничение прав БД-пользователя, TLS, ротация секретов.

Минимальные шаги подготовки окружения:

- настроить PostgreSQL и broker
- создать переменные окружения для Django/Celery
- применить миграции
- поднять web и worker
- включить мониторинг, логирование и алерты

