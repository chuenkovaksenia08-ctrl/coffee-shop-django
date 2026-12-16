# CoffeeShop — Django + PostgreSQL + Docker

Веб-приложение интернет-магазина кофе.

## Запуск

```bash
docker compose up --build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py createsuperuser
