.PHONY: help up down build test lint typecheck migrate seed clean

help:
	@echo "EduFinance AI - Development Commands"
	@echo ""
	@echo "Docker:"
	@echo "  make up           - Start all services"
	@echo "  make down         - Stop all services"
	@echo "  make build        - Build all images"
	@echo "  make logs         - View logs"
	@echo ""
	@echo "Backend:"
	@echo "  make backend-test     - Run backend tests"
	@echo "  make backend-lint     - Run backend linting"
	@echo "  make backend-typecheck - Run backend type checking"
	@echo "  make migrate          - Run database migrations"
	@echo "  make seed             - Seed database with initial data"
	@echo ""
	@echo "Frontend:"
	@echo "  make frontend-test     - Run frontend tests"
	@echo "  make frontend-lint     - Run frontend linting"
	@echo "  make frontend-typecheck - Run frontend type checking"
	@echo "  make frontend-build    - Build frontend for production"
	@echo ""
	@echo "Full stack:"
	@echo "  make test        - Run all tests"
	@echo "  make lint        - Run all linting"
	@echo "  make typecheck   - Run all type checking"
	@echo "  make clean       - Clean build artifacts"

up:
	docker compose up --build -d

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f

backend-test:
	docker compose exec backend python -m pytest -v

backend-lint:
	docker compose exec backend ruff check .

backend-typecheck:
	docker compose exec backend mypy app

migrate:
	docker compose exec backend alembic upgrade head

seed:
	docker compose exec backend python scripts/seed_all.py

frontend-test:
	docker compose exec frontend npm run test

frontend-lint:
	docker compose exec frontend npm run lint

frontend-typecheck:
	docker compose exec frontend npx tsc --noEmit

frontend-build:
	docker compose exec frontend npm run build

test: backend-test frontend-test

lint: backend-lint frontend-lint

typecheck: backend-typecheck frontend-typecheck

clean:
	docker compose down -v
	rm -rf frontend/.next frontend/node_modules backend/__pycache__ backend/.pytest_cache backend/storage/reports/*.pdf