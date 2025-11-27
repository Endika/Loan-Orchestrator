.PHONY: help up down backend-up frontend-up backend-down frontend-down logs test backend-check frontend-check install-hooks clean

help:
	@echo "Available commands:"
	@echo "  make up              - Start all services (backend, frontend, postgres)"
	@echo "  make down            - Stop all services"
	@echo "  make backend-up      - Start only backend and postgres"
	@echo "  make frontend-up     - Start only frontend"
	@echo "  make backend-down    - Stop backend and postgres"
	@echo "  make frontend-down   - Stop frontend"
	@echo "  make logs            - Show logs from all services"
	@echo "  make test            - Run backend tests"
	@echo "  make check           - Run backend checks (lint, type-check, test)"
	@echo "  make install-hooks   - Install pre-commit hooks"
	@echo "  make clean           - Remove all containers and volumes"

up:
	docker-compose up -d
	@echo "All services started. Backend: http://localhost:8000, Frontend: http://localhost:3000"

down:
	docker-compose down

backend-up:
	docker-compose up -d postgres backend
	@echo "Backend started at http://localhost:8000"

frontend-up:
	docker-compose up -d frontend
	@echo "Frontend started at http://localhost:3000"

backend-down:
	docker-compose down postgres backend

frontend-down:
	docker-compose down frontend

logs:
	docker-compose logs -f

test:
	cd backend && docker-compose run --rm backend pytest -v

backend-check:
	cd backend && make check-all

frontend-check:
	cd frontend && npm test -- --watchAll=false --passWithNoTests

install-hooks:
	./scripts/install-hooks.sh

clean:
	docker-compose down -v
	docker system prune -f

