# Wallet API

REST API для работы с кошельками пользователей, реализованное на FastAPI

## Функционал

- Создание и управление кошельками
- Операции пополнения (DEPOSIT) и снятия (WITHDRAW)
- Получение текущего баланса
- Обработка параллельных операций
- Docker и Docker Compose поддержка
- Миграции БД через Alembic
- OpenAPI документация

## Быстрый старт

### Требования
- Docker
- Docker Compose

### Установка и запуск

1. Клонировать репозиторий:
```bash
git clone https://github.com/levitus-Kt/wallet-api.git
cd wallet-api
```

2. Создать .env файл:
```.env
DATABASE_URL=postgresql+asyncpg://db_user:db_pass@db:5432/wallet_db

DB_USER=db_user
DB_PASSWORD=db_pass
DB_NAME=wallet_db
```

3. Запустить приложение:
```bash
docker-compose up -d
```

4. Открыть документацию API:
```
http://localhost:8000/docs
```

## Остановка приложения

```bash
docker-compose down

# С удалением данных БД
docker-compose down -v
```

## Тестирование

Запуск тестов в контейнере:
```bash
docker-compose exec app pytest -v
```

Запуск отдельных тестов:
```bash
# Только тесты конкурентности
docker-compose exec app pytest tests/test_concurrent.py -v

# Только тесты API
docker-compose exec app pytest tests/test_wallet_api.py -v
```

## Миграции БД

### Создание новой миграции
```bash
docker-compose exec app alembic revision --autogenerate -m "Описание миграции"
```

### Применение миграций
```bash
docker-compose exec app alembic upgrade head
```

### Откат на предыдущую версию
```bash
docker-compose exec app alembic downgrade -1
```

## Документация

### Swagger UI
Доступна по адресу: `http://localhost:8000/docs`