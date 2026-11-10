# MentorProof

Платформа взаимного обучения и подтверждения профессиональных навыков
(Proof-of-Skill).

**Стек:** FastAPI · React (Vite) · PostgreSQL · Docker Compose.

## Быстрый старт

Требования: Docker Engine 24+, Docker Compose v2.24+.

```bash
cp .env.example .env     # Linux / macOS
copy .env.example .env   # Windows
docker compose up -d --build --wait
```

В `.env` задан `COMPOSE_FILE=infra/docker-compose.dev.yml`, поэтому флаги
`-f` и `--env-file` не нужны. Команда работает одинаково на Linux, macOS и
Windows.

На Linux/macOS можно короче:

```bash
make up
```

`make up` сам создаст `.env` из `.env.example`, если файла ещё нет.
Остальные команды: `make help`, `make down`, `make logs`, `make ps`,
`make clean`.

После запуска доступны:

| Сервис     | Адрес                            |
| ---------- | -------------------------------- |
| Frontend   | http://localhost:5173            |
| Backend    | http://localhost:8000            |
| Swagger    | http://localhost:8000/docs       |
| Health     | http://localhost:8000/health     |
| PostgreSQL | `localhost:5432` (`mentorproof`) |

Остановка:

```bash
docker compose down      # любая ОС
make down                # Linux / macOS
```

Остановка с удалением данных PostgreSQL и `node_modules`:

```bash
docker compose down -v   # любая ОС
make clean               # Linux / macOS
```

Подробнее — в [`infra/README.md`](infra/README.md).

## Начальные данные

Backend при старте применяет миграции Alembic и, если `SEED_ON_STARTUP=true`,
загружает демо-данные: хабы (категории), навыки, пользователей и публикации.

```bash
make seed      # повторно загрузить начальные данные
make migrate   # применить только миграции
```

Скрипт идемпотентен: повторный запуск не создаёт дубликаты. Демо-пользователи
имеют адреса вида `anna.smirnova@mentorproof.local`, пароль задаётся
переменной `SEED_DEMO_PASSWORD` в `.env`.

## Структура проекта

```text
backend/   FastAPI-приложение, Alembic, тесты
frontend/  React-приложение на Vite
infra/     Docker Compose и инфраструктурные конфиги
docs/      ТЗ, API-контракт, схема БД, git-workflow
.github/   CI
```

## Документация

- [Техническое задание](docs/ТЗ_2.0.md)
- [API-контракт](docs/API-контракт.md)
- [Схема БД](docs/Схема_БД.md)
- [Git workflow](docs/git-workflow.md)
