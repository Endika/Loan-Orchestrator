#!/bin/bash
set -e

echo "Waiting for PostgreSQL to be ready..."
until pg_isready -h postgres -U loanuser -d loandb; do
  echo "PostgreSQL is unavailable - sleeping"
  sleep 1
done

echo "PostgreSQL is up - initializing database..."
python -m scripts.init_db

echo "Seeding database with sample data..."
python -m scripts.seed_db || echo "Warning: Seed failed or data already exists"

echo "Starting FastAPI application..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
