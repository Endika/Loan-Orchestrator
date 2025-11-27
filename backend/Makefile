.PHONY: help install test lint type-check format check-all clean init-db seed-db

help:
	@echo "Available commands:"
	@echo "  make install       - Install dependencies with Poetry"
	@echo "  make test          - Run tests with pytest"
	@echo "  make test-cov      - Run tests with coverage"
	@echo "  make lint          - Run ruff linter"
	@echo "  make format        - Format code with ruff"
	@echo "  make type-check    - Run mypy type checker"
	@echo "  make check-all     - Run all checks (lint, type-check, test)"
	@echo "  make init-db        - Initialize database tables"
	@echo "  make seed-db        - Seed database with sample data"
	@echo "  make clean         - Remove cache and coverage files"

install:
	poetry install

test:
	poetry run pytest

test-cov:
	poetry run pytest --cov=app --cov-report=term-missing

lint:
	poetry run ruff check .

format:
	poetry run ruff format .

type-check:
	poetry run mypy app

check-all: lint type-check test
	@echo "All checks passed!"

init-db:
	poetry run python -m scripts.init_db

seed-db:
	poetry run python -m scripts.seed_db

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache
	rm -rf htmlcov .coverage .coverage.*
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

