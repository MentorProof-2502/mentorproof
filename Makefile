# MentorProof — команды для локальной разработки.
# Запуск: make help

COMPOSE ?= docker compose
COMPOSE_FILE ?= infra/docker-compose.dev.yml
ENV_FILE ?= .env
COMPOSE_CMD = $(COMPOSE)

.DEFAULT_GOAL := help

.PHONY: help env config up down restart ps logs logs-backend logs-frontend logs-db build deps migrate seed reset-db shell-backend shell-db clean

help: ## Показать список команд
	@echo "MentorProof — локальная разработка"
	@echo ""
	@echo "  make up              собрать и запустить стенд"
	@echo "  make down            остановить стенд (данные сохраняются)"
	@echo "  make restart         перезапустить стенд"
	@echo "  make ps              статус контейнеров и healthcheck"
	@echo "  make logs            логи всех сервисов"
	@echo "  make logs-backend    логи backend"
	@echo "  make logs-frontend   логи frontend"
	@echo "  make logs-db         логи PostgreSQL"
	@echo "  make build           пересобрать образы"
	@echo "  make deps            обновить node_modules после изменения package-lock.json"
	@echo "  make migrate         применить миграции Alembic"
	@echo "  make seed            применить миграции и заполнить БД демо-данными"
	@echo "  make reset-db        удалить только локальную БД и создать её заново"
	@echo "  make config          проверить compose-конфиг"
	@echo "  make shell-backend   shell внутри backend"
	@echo "  make shell-db        shell внутри PostgreSQL"
	@echo "  make clean           остановить и удалить контейнеры и volumes"

env: ## Создать .env из .env.example и задать COMPOSE_FILE
	@test -f $(ENV_FILE) || (cp .env.example $(ENV_FILE) && echo "Создан $(ENV_FILE) из .env.example")
	@grep -q '^COMPOSE_FILE=' $(ENV_FILE) || echo 'COMPOSE_FILE=$(COMPOSE_FILE)' >> $(ENV_FILE)

config: env ## Проверить compose-конфиг
	$(COMPOSE_CMD) config

up: env ## Собрать и запустить стенд
	$(COMPOSE_CMD) up -d --build --wait

down: env ## Остановить стенд
	$(COMPOSE_CMD) down

restart: down up ## Перезапустить стенд

ps: env ## Статус контейнеров
	$(COMPOSE_CMD) ps

logs: env ## Логи всех сервисов
	$(COMPOSE_CMD) logs -f

logs-backend: env ## Логи backend
	$(COMPOSE_CMD) logs -f backend

logs-frontend: env ## Логи frontend
	$(COMPOSE_CMD) logs -f frontend

logs-db: env ## Логи PostgreSQL
	$(COMPOSE_CMD) logs -f db

build: env ## Пересобрать образы
	$(COMPOSE_CMD) build

deps: env ## Обновить node_modules после изменения package-lock.json
	$(COMPOSE_CMD) run --rm --no-deps frontend npm ci --no-audit --no-fund

migrate: env ## Применить миграции Alembic
	$(COMPOSE_CMD) exec backend alembic upgrade head

seed: migrate ## Применить миграции и заполнить БД демонстрационными данными
	$(COMPOSE_CMD) exec backend python scripts/seed_data.py

reset-db: env ## Удалить только локальную БД и создать её заново
	$(COMPOSE_CMD) stop backend db
	$(COMPOSE_CMD) rm -f db
	docker volume rm mentorproof_pg_data
	$(COMPOSE_CMD) up -d --wait db backend
	$(MAKE) migrate

shell-backend: env ## Shell внутри backend
	$(COMPOSE_CMD) exec backend sh

shell-db: env ## Shell внутри PostgreSQL
	$(COMPOSE_CMD) exec db sh

clean: env ## Остановить стенд и удалить volumes
	$(COMPOSE_CMD) down -v --remove-orphans
