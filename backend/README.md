# Loan Orchestrator Backend

Loan application orchestration system with configurable pipelines. FastAPI backend that allows you to define and execute custom pipelines to evaluate loan applications through different configurable rules and steps.

## 🚀 Features

- **Configurable Pipelines**: Define custom pipelines with multiple evaluation steps
- **JWT Authentication**: Secure authentication system with JWT tokens
- **Multiple Step Executors**:
  - DTI Rule: Debt-to-income ratio validation
  - Amount Policy: Amount limits per country
  - Risk Scoring: Risk scoring system
  - Sentiment Check: Loan purpose analysis (with optional OpenAI)
- **RESTful API**: Automatic documentation with Swagger/ReDoc
- **PostgreSQL Database**: Data persistence with SQLAlchemy
- **Flexible Configuration**: Environment variables for customization

## 📋 Requirements

- Python 3.12 or higher
- PostgreSQL 12 or higher
- Docker and Docker Compose (optional, for containerized execution)
- Poetry (recommended) or pip

## 🛠️ Quick Installation

### Option 1: With Docker (Recommended) 🐳

```bash
# 1. Create configuration file
cd backend
cp env.template .env

# 2. Start services
docker-compose up -d postgres backend

# 3. Initialize database
docker-compose exec backend python scripts/init_db.py

# 4. (Optional) Populate with sample data
docker-compose exec backend python scripts/seed_db.py
```

### Option 2: Local Execution 💻

```bash
# 1. Install dependencies
cd backend
poetry install
poetry shell

# 2. Create configuration file
cp env.template .env
# Edit .env with your configuration

# 3. Configure PostgreSQL
# Create database and user (see configuration section)

# 4. Initialize database
make init-db

# 5. (Optional) Populate with sample data
make seed-db

# 6. Run server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the `backend/` directory based on `env.template`:

```env
# Database
DATABASE_URL=postgresql://loanuser:loanpass@postgres:5432/loandb

# OpenAI (optional, only if using sentiment analysis)
OPENAI_API_KEY=

# JWT Authentication
SECRET_KEY=your-very-secure-secret-key-here

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=text

# Loan policy (optional, JSON)
# DEFAULT_AMOUNT_CAPS={"ES": 30000, "FR": 25000, "DE": 35000, "OTHER": 20000}
```

**Generate secure secret key:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Local PostgreSQL Configuration

If running without Docker, configure PostgreSQL:

```sql
CREATE DATABASE loandb;
CREATE USER loanuser WITH PASSWORD 'loanpass';
GRANT ALL PRIVILEGES ON DATABASE loandb TO loanuser;
```

Or update `DATABASE_URL` in `.env` with your credentials.

## 📚 Usage

### API Access

Once the server is started, access:

- **API Base**: http://localhost:8000
- **Health Check**: http://localhost:8000/health
- **Swagger Documentation**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc

### Authentication

**Get token:**
```bash
curl -X POST "http://localhost:8000/api/auth/login-json" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin"}'  # these credentials cannot be created in PROD environment
```

**Use token in requests:**
```bash
TOKEN="your_token_here"
curl -X GET "http://localhost:8000/api/applications" \
  -H "Authorization: Bearer $TOKEN"
```

### Main Endpoints

#### Authentication
- `POST /api/auth/login` - Login (form-data)
- `POST /api/auth/login-json` - Login (JSON)

#### Applications (require authentication)
- `POST /api/applications` - Create application
- `GET /api/applications` - List applications

#### Pipelines
- `POST /api/pipelines` - Create pipeline
- `GET /api/pipelines` - List pipelines
- `GET /api/pipelines/{id}` - Get pipeline
- `PUT /api/pipelines/{id}` - Update pipeline
- `DELETE /api/pipelines/{id}` - Delete pipeline

#### Executions (Runs)
- `POST /api/runs` - Execute pipeline on an application
- `GET /api/runs` - List executions
- `GET /api/runs/{id}` - Get execution

### Complete Example

```bash
# 1. Get token
TOKEN=$(curl -s -X POST "http://localhost:8000/api/auth/login-json" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin"}' | jq -r '.access_token')

# 2. Create application
curl -X POST "http://localhost:8000/api/applications" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "applicant_name": "Ana García",
    "amount": 12000,
    "monthly_income": 4000,
    "declared_debts": 500,
    "country": "ES",
    "loan_purpose": "Home renovation"
  }'

# 3. Execute pipeline
curl -X POST "http://localhost:8000/api/runs" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "application_id": 1,
    "pipeline_id": 1
  }'
```

## 🏗️ Project Structure

```
backend/
├── app/
│   ├── api/              # API endpoints
│   │   ├── auth.py       # Authentication
│   │   ├── applications.py
│   │   ├── pipelines.py
│   │   └── runs.py
│   ├── core/             # Configuration and utilities
│   │   ├── config.py     # Application configuration
│   │   ├── container.py  # Dependency injection
│   │   └── logging.py    # Logging configuration
│   ├── domain/           # Business logic
│   │   ├── entities/     # Domain entities
│   │   ├── repositories/ # Repository interfaces
│   │   └── services/     # Domain services
│   ├── infrastructure/   # Technical implementations
│   │   ├── database/     # Database configuration
│   │   ├── models/       # SQLAlchemy models
│   │   ├── repositories/ # Repository implementations
│   │   └── services/     # Technical services
│   └── main.py          # Entry point
├── alembic/             # Database migrations
├── scripts/             # Utility scripts
│   ├── init_db.py      # Initialize database
│   └── seed_db.py      # Sample data
├── tests/               # Tests
├── .env                 # Environment variables (not committed)
├── env.template         # Environment variables template
├── pyproject.toml       # Poetry configuration
└── README.md           # This file
```

## 🧪 Testing

```bash
# Run all tests
make test
# or
poetry run pytest

# With coverage
make test-cov
# or
poetry run pytest --cov=app --cov-report=html

# Specific tests
poetry run pytest tests/test_pipeline_executor.py -v
```

## 🔍 Development

### Useful Commands

```bash
# Install dependencies
make install

# Linting
make lint

# Format code
make format

# Type checking
make type-check

# Run all checks
make check-all

# Clean temporary files
make clean
```

## 🐛 Troubleshooting

### Error: "Connection refused" to PostgreSQL
- Verify that PostgreSQL is running
- Check the URL in `.env`
- If using Docker, wait for PostgreSQL to be ready

### Error: "Module not found"
- Make sure the virtual environment is activated
- Run `poetry install` or `make install`

### Error: "Table does not exist"
- Run `make init-db` or `python scripts/init_db.py`
- Or run migrations: `alembic upgrade head`

### Server does not start
- Verify that port 8000 is not in use
- Check logs: `docker-compose logs backend` or in terminal

## 🔐 Security

- **Never commit the `.env` file** to version control
- Use different keys for development and production
- The `SECRET_KEY` must be a secure random string of at least 32 characters
- In production, use system environment variables instead of `.env` files
