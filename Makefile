VERSION := $(shell sed -n 's/^version = "\(.*\)"/\1/p' pyproject.toml | head -n 1)

sync:
	uv sync --all-groups

lock:
	uv lock --upgrade

run:
	uv run python main.py

dev:
	uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 5000

test:
	uv run pytest tests -m "not e2e"

test-e2e:
	uv run playwright install chromium
	uv run pytest tests -m e2e

re:
	docker compose up -d --force-recreate app

up:
	mkdir -p data
	docker compose up -d --force-recreate

down:
	docker compose down

down-v:
	docker compose down -v

logs:
	docker compose logs -f app

proxy:
	docker compose up -d --force-recreate proxy

logs-proxy:
	docker compose logs -f proxy

build:
	docker compose build

exec:
	docker compose exec app bash

vps-up:
	mkdir -p data
	APP_VERSION=$(VERSION) docker compose -f docker-compose-vps.yaml up -d --force-recreate

vps-pull:
	APP_VERSION=$(VERSION) docker compose -f docker-compose-vps.yaml pull

vps-down:
	docker compose -f docker-compose-vps.yaml down

vps-logs:
	docker compose -f docker-compose-vps.yaml logs -f app
