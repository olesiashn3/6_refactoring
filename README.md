# Restaurant Service

[![CI](https://github.com/olesiashn3/6_refactoring/actions/workflows/ci.yml/badge.svg)](https://github.com/olesiashn3/6_refactoring/actions/workflows/ci.yml)

Python/FastAPI-сервіс для оформлення ресторанних замовлень. Проєкт містить
контейнеризацію через Docker, запуск через `docker-compose`, PostgreSQL,
CI/CD pipeline, автоматичні тести та інструкції для розгортання.

## Можливості

- перегляд меню ресторану;
- додавання страв у меню;
- реєстрація клієнта;
- створення замовлення;
- перегляд і скасування замовлень;
- перевірка стану сервісу та підключення до бази через `/health`.

## Запуск через Docker

1. Переконайтесь, що встановлено Docker Desktop.
2. У корені проєкту виконайте:

```bash
docker compose up --build
```

3. Відкрийте застосунок у браузері:

- API: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

Для запуску тестів у Docker використайте:

```bash
docker compose --profile test run --rm tests
```

Для зупинки контейнерів:

```bash
docker compose down
```

Якщо потрібно також видалити volume PostgreSQL:

```bash
docker compose down -v
```

## Локальний запуск без Docker

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn src.main:app --reload
```

Після запуску сервіс буде доступний за адресою `http://localhost:8000`.

## Змінні середовища

- `APP_NAME` - назва застосунку, яка відображається в FastAPI.
- `DATABASE_URL` - рядок підключення до PostgreSQL. У Docker Compose
  використовується значення
  `postgresql://restaurant:restaurant@db:5432/restaurant`.
- `PYTHONPATH` - шлях до кореня застосунку для тестового контейнера.

Якщо `DATABASE_URL` не задано, основна бізнес-логіка працює локально, а
`/health` показує статус бази як `not_configured`.

## Основні endpoint-и

- `GET /` - базова інформація про сервіс.
- `GET /health` - статус застосунку та доступності PostgreSQL.
- `GET /menu` - список страв.
- `POST /menu` - додавання нової страви.
- `POST /customers` - створення клієнта.
- `POST /orders` - створення замовлення для клієнта.
- `GET /orders` - список замовлень.
- `GET /orders/{order_id}` - перегляд одного замовлення.
- `POST /orders/{order_id}/cancel` - скасування замовлення.

Приклад створення клієнта:

```bash
curl -X POST http://localhost:8000/customers \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Olesia\"}"
```

Приклад створення замовлення:

```bash
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d "{\"customer_name\":\"Olesia\",\"dishes\":[\"Pizza\"]}"
```

## Тести та статичний аналіз

Для локальної перевірки виконайте:

```bash
flake8 src tests
pytest -q
```

Тести перевіряють реєстрацію клієнтів, створення та скасування замовлень,
обробку помилок для неіснуючих страв/замовлень і базові HTTP endpoint-и.

## CI/CD

Pipeline описано у `.github/workflows/ci.yml`. Він автоматично виконує:

- встановлення Python 3.12;
- встановлення залежностей із `requirements.txt`;
- статичний аналіз через `flake8`;
- запуск тестів через `pytest`;
- збірку Docker-образу `restaurant-devops-lab:ci`.

Після push або pull request у GitHub результат буде видно у вкладці
`Actions`.

## Перевірка результату

1. Запустіть `docker compose up --build`.
2. Перейдіть на `http://localhost:8000/docs`.
3. Виконайте `POST /customers`, потім `POST /orders`.
4. Перевірте створене замовлення через `GET /orders`.
5. Переконайтесь, що `GET /health` повертає `"status": "ok"` і
   `"database": "ok"`.
