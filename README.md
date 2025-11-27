# Loan Orchestrator

A minimal loan application orchestrator where applications are processed through a configurable pipeline of steps and end in one of: APPROVED|REJECTED|NEEDS_REVIEW.

## Architecture

- **Backend**: FastAPI with DDD (Domain-Driven Design) and Hexagonal Architecture
  - **Dependency Injection**: Using `dependency-injector` library for SOLID principles
  - **Domain Layer**: Entities, repositories interfaces, and domain services
  - **Application Layer**: Use cases (business logic orchestration)
  - **Infrastructure Layer**: Database adapters, external services (OpenAI)
  - **API Layer**: FastAPI routes with dependency injection
- **Frontend**: React + TypeScript with a simple, functional UI
- **Database**: PostgreSQL with SQLAlchemy (async)
- **AI Integration**: OpenAI API for sentiment analysis (bonus step)

## Project Structure

```
.
├── backend/          # FastAPI application
│   ├── app/
│   │   ├── domain/   # Domain models and business logic
│   │   ├── application/  # Use cases
│   │   ├── infrastructure/  # External adapters (DB, API clients)
│   │   ├── api/      # FastAPI routes
│   │   └── main.py
│   └── tests/
├── frontend/         # React + TypeScript application
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── App.tsx
│   └── package.json
├── docker-compose.yml
└── Makefile
```

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Make (optional, for convenience commands)
- OpenAI API key (for sentiment check step - optional)

### Running the Project

```bash
# Start all services (backend, frontend, postgres)
make up

# Or start individually
make backend-up
make frontend-up

# Stop all services
make down

# View logs
make logs
```

### Web Interface

Once the services are running, you can access the web interface at:

**http://localhost:3000**

The web interface provides a user-friendly way to:
- Create and manage loan applications
- Create and configure pipelines
- Run pipelines on applications
- View run results and logs
- Monitor the status of all applications and runs

Alternatively, you can interact with the system programmatically using the API endpoints described below.

### Environment Variables

Create a `.env` file in the root directory (optional, defaults are provided in docker-compose.yml):

```env
DATABASE_URL=postgresql://loanuser:loanpass@postgres:5432/loandb
OPENAI_API_KEY=your_openai_api_key_here  # Optional for sentiment check
```

**Note**: The database will be automatically initialized when the backend container starts for the first time.

## API Endpoints

### Applications

- `POST /api/applications` - Create a new loan application
- `GET /api/applications` - List all applications

### Pipelines

- `POST /api/pipelines` - Create a new pipeline
- `GET /api/pipelines` - List all pipelines
- `GET /api/pipelines/{id}` - Get pipeline details
- `PUT /api/pipelines/{id}` - Update pipeline
- `DELETE /api/pipelines/{id}` - Delete pipeline

### Runs

- `POST /api/runs` - Run a pipeline for an application
- `GET /api/runs` - List all runs
- `GET /api/runs/{id}` - Get run details with logs

## Example cURL Commands

```bash
# Create an application
curl -X POST http://localhost:8000/api/applications \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_name": "Ana",
    "amount": 12000,
    "monthly_income": 4000,
    "declared_debts": 500,
    "country": "ES",
    "loan_purpose": "Home renovation"
  }'

# Create a pipeline
curl -X POST http://localhost:8000/api/pipelines \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Default Pipeline",
    "steps": [
      {"step_type": "dti_rule", "params": {"max_dti": 0.40}},
      {"step_type": "amount_policy", "params": {"caps": {"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}}},
      {"step_type": "risk_scoring", "params": {"approve_threshold": 45}}
    ],
    "terminal_rules": [
      {"condition": "dti_rule.failed OR amount_policy.failed", "status": "REJECTED"},
      {"condition": "risk_scoring.risk <= risk_scoring.approve_threshold", "status": "APPROVED"},
      {"condition": "true", "status": "NEEDS_REVIEW"}
    ]
  }'

# Run a pipeline
curl -X POST http://localhost:8000/api/runs \
  -H "Content-Type: application/json" \
  -d '{
    "application_id": 1,
    "pipeline_id": 1
  }'

# Get run details
curl http://localhost:8000/api/runs/1
```

## Testing

```bash
# Backend tests (once implemented)
cd backend
make test

# Or with pytest directly (using Poetry)
poetry run pytest -v

# Or with pip
pytest -v
```

## Pre-commit Hooks

This project includes pre-commit hooks that automatically run checks before each commit:

- **Backend checks**: `make check` (lint, type-check, test)
- **Frontend tests**: `npm test`

### Installation

After cloning the repository, install the hooks:

```bash
# Using make
make install-hooks

# Or directly
./scripts/install-hooks.sh
```

The hook will automatically run before each commit. If any check fails, the commit will be blocked.

To skip the hook for a single commit (not recommended), use:
```bash
git commit --no-verify
```

## Dependency Injection

The backend uses `dependency-injector` for managing dependencies following SOLID principles:

- **Container** (`app/core/container.py`): Central dependency injection container
- **Domain Services**: Step executors are injected into the pipeline executor
- **Repositories**: Injected via FastAPI's dependency system with database session
- **Use Cases**: Receive repositories and services through dependency injection
- **External Services**: OpenAI service is injected into step executors that need it

This architecture ensures:

- **Inversion of Dependencies**: High-level modules don't depend on low-level modules
- **Testability**: Easy to mock dependencies for testing
- **Maintainability**: Clear separation of concerns
- **Flexibility**: Easy to swap implementations (e.g., different database, different AI service)

## Database Initialization

The database is automatically initialized when the backend container starts. Tables are created using the `scripts/init_db.py` script which runs in the container's entrypoint.

To manually initialize or reset the database:

```bash
# Using docker-compose
docker-compose exec backend python scripts/init_db.py

# Or run Alembic migrations (once set up)
docker-compose exec backend alembic upgrade head
```

## Review Scenarios

Test with these inputs (default pipeline/params):

1. **Ana**: 12000 loan, 4000 income, 500 debts, ES → APPROVED
2. **Luis**: 28000 loan, 2000 income, 1200 debts, OTHER → REJECTED
3. **Mia**: 20000 loan, 3000 income, 900 debts, FR → NEEDS_REVIEW
4. **Eva** (bonus): 15000 loan, 5000 income, 200 debts, ES, purpose "gambling" → REJECTED

## AI Use

This project uses AI in two ways:

1. **Development**: AI tools were used to generate boilerplate code, set up project structure, and implement complex business logic following DDD principles.
2. **Runtime**: The sentiment_check step uses OpenAI API to analyze loan purposes and detect risky keywords.

## Technology Stack

- **Backend**: FastAPI, SQLAlchemy, Alembic, Pydantic
- **Frontend**: React, TypeScript, Vite, TailwindCSS
- **Database**: PostgreSQL
- **AI**: OpenAI API (optional)
