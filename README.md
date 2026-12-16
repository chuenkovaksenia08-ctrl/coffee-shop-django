@"
# CoffeeShop — Django + PostgreSQL + Docker

Веб-приложение интернет-магазина кофе.

## Запуск
docker compose up --build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py createsuperuser

## Функционал
- Каталог с фильтрами (тип, объём, цена, обжарка)
- Регистрация/авторизация (гость, пользователь, админ)
- Корзина и оформление заказа
- Экспорт отчётов в xlsx из админки
"@ | Out-File -FilePath README.md -Encoding utf8

git add README.md
git commit -m "docs: add README"
git push
