

```markdown
# CoffeeShop — Django + PostgreSQL + Docker

Веб-приложение интернет-магазина кофе.

## Запуск

```bash
docker compose up --build
docker compose run --rm web python manage.py migrate
docker compose run --rm web python manage.py createsuperuser
```

Сайт: http://localhost:8001/

## Страницы

- Каталог: http://localhost:8001/
- Вход: http://localhost:8001/accounts/login/
- Корзина: http://localhost:8001/cart/
- Оформление заказа: http://localhost:8001/checkout/
- Экспорт xlsx (админ): http://localhost:8001/export/
- Админка: http://localhost:8001/admin/

## Функционал

- Каталог с фильтрами: тип кофе, объём, максимальная цена, обжарка
- Регистрация и авторизация: гость, зарегистрированный пользователь, администратор
- Корзина в сессии, изменение количества товара
- Оформление заказа: создание Order и OrderItem, списание остатка
- Экспорт отчёта в xlsx с выбором таблиц и полей (только администратор)

## Технологии

- Python 3.12
- Django 5.2
- PostgreSQL 16
- Docker, Docker Compose
- openpyxl
```

4. Внизу в поле **Commit changes** напиши `docs: fix README formatting`.
5. Нажми зелёную кнопку **Commit changes**.

## Почему сейчас так выглядит

На скриншоте видно, что после `createsuperuser` идёт `Сайт: http://localhost:8001/`, и всё это внутри серого блока кода. Значит, закрывающие ```` ``` ```` после команд не сработали — GitHub думает, что код продолжается до конца файла. После вставки чистого текста выше закрывающие кавычки будут на месте, и разделы «Страницы», «Функционал», «Технологии» отобразятся как обычные списки с заголовками.

Напиши после сохранения — проверим, что README выглядит правильно.
