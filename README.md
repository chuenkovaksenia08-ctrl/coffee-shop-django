# CoffeeShop — Django + PostgreSQL + Docker

Веб-приложение интернет-магазина кофе.

## Запуск

```bash
docker compose up --build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py createsuperuser
Сайт: http://localhost:8001/

Страницы
Каталог: http://localhost:8001/

Вход: http://localhost:8001/accounts/login/

Корзина: http://localhost:8001/cart/

Оформление заказа: http://localhost:8001/checkout/

Экспорт xlsx (админ): http://localhost:8001/export/

Админка: http://localhost:8001/admin/

Функционал
Каталог с фильтрами: тип кофе, объём, максимальная цена, обжарка

Регистрация и авторизация: гость, зарегистрированный пользователь, администратор

Корзина в сессии, изменение количества товара

Оформление заказа: создание Order и OrderItem, списание остатка

Экспорт отчёта в xlsx с выбором таблиц и полей (только администратор)

Технологии
Python 3.12

Django 5.2

PostgreSQL 16

Docker, Docker Compose

openpyxl

text

5. Внизу в поле **Commit changes** напиши `docs: fix README` и нажми зелёную кнопку **Commit changes**.

## Если хочешь сделать через VS Code и терминал

Открой в VS Code файл `README.md` в корне `coffee-shop\coffee-shop`, замени содержимое на текст выше (без PowerShell-обёрток), сохрани `Ctrl+S`, затем в терминале:

```powershell
git add README.md
git commit -m "docs: fix README"
git push
