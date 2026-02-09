# Orders Service

Скелет сервиса заказов на FastAPI с PostgreSQL, Redis, RabbitMQ и Celery.

## Быстрый старт

1. Скопируйте `.env.example` в `.env` и заполните значения.
2. Запустите инфраструктуру и сервисы:

```
docker compose up --build
```

## Сервисы

- API: `http://localhost:8000`
- RabbitMQ UI: `http://localhost:15672` (guest/guest)
