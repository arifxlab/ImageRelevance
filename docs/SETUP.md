# Setup and Installation Guide

## Overview

This guide explains how to install, configure, run, test, and verify the
FlyRank Capstone — Image Relevance & Auto-Tagging backend locally.

The project uses Python, FastAPI, PostgreSQL with pgvector, Redis, Celery,
SQLAlchemy, Alembic, and Docker Compose.

## Prerequisites

Install:

- Python 3.11+
- Git
- Docker Desktop with Docker Compose
- A JetBrains IDE such as PyCharm is recommended

Verify:

    python --version
    git --version
    docker --version
    docker compose version

## Clone the Repository

Clone the repository and enter the project directory:

    git clone https://github.com/arifxlab/ImageRelevance.git
    cd ImageRelevance

## Create the Python Virtual Environment

Create the virtual environment:

    python -m venv .venv

Activate it in PowerShell:

    .\.venv\Scripts\Activate.ps1

## Install Dependencies

Upgrade pip:

    python -m pip install --upgrade pip

Install runtime dependencies:

    pip install -r requirements.txt

Install development dependencies:

    pip install -r requirements-dev.txt

Install the packages the requirements files do not list yet:

    pip install greenlet pytest pytest-asyncio

## Environment Configuration

Create the local environment file:

    Copy-Item .env.example .env

The environment configuration controls application settings such as:

- Application environment
- Debug mode
- Logging level
- PostgreSQL connection
- Redis connection
- AI provider configuration
- Embedding provider configuration

Never commit real secrets to Git.

.env.example should contain safe placeholder values. The local .env file must remain outside source control.

## Start Infrastructure

Start PostgreSQL and Redis:

    docker compose up -d

Check service status:

    docker compose ps

The PostgreSQL service should become healthy before migrations are applied.

## Database Setup

Apply all Alembic migrations:

    alembic upgrade head

Check the current migration:

    alembic current

The development database is:

    image_relevance

The test database is:

    image_relevance_test

The test database is not created by Docker Compose. Create it, then migrate it by
pointing `DATABASE_URL` at it:

    docker compose exec postgres createdb -U postgres image_relevance_test
    $env:DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/image_relevance_test"
    alembic upgrade head
    Remove-Item Env:DATABASE_URL

The test suite truncates its tables, so never point it at a database you want to keep.

Database schema changes should be managed through Alembic migrations.

## Run the FastAPI Application

Start the development server:

    uvicorn app.main:app --reload

The API is available at:

    http://127.0.0.1:8000

Interactive API documentation:

    http://127.0.0.1:8000/docs

OpenAPI schema:

    http://127.0.0.1:8000/openapi.json

## Verify Health

Check the health endpoint:

    curl http://127.0.0.1:8000/health

Expected response:

    {
      "status": "ok",
      "service": "FlyRank Capstone — Image Relevance & Auto-Tagging"
    }

Check dependency readiness:

    curl http://127.0.0.1:8000/ready

Expected response:

    {
      "status": "ready",
      "postgres": "ok",
      "redis": "ok"
    }

The readiness endpoint verifies PostgreSQL and Redis connectivity.

## Run the Celery Worker

Background processing uses Celery with Redis as the broker.

For the Windows development environment, start the worker with:

    celery -A app.workers.celery_app.celery_app worker --loglevel=INFO --pool=solo

The solo pool avoids multiprocessing issues that can occur with Celery on Windows.

The worker provides asynchronous processing with retry and failure handling.

## Run Tests

Run the complete regression suite:

    python -m pytest -q

Run evaluation tests:

    python -m pytest tests/test_evaluation.py -q

Run the mismatch guard evaluation:

    python scripts/evaluate.py

Run the ranking evaluation:

    python scripts/evaluate_ranking.py

Current deterministic evaluation baseline:

- Mismatch guard accuracy: 100% (9/9)
- Ranking Precision@1: 75% (3/4)

These metrics validate deterministic fixtures and regression behavior. They are not production-scale model accuracy claims.

## Run Quality Checks

Run Ruff:

    python -m ruff check .

Verify formatting:

    python -m ruff format --check .

Run mypy:

    python -m mypy app

All quality gates should pass before committing changes.

## Development Workflow

The project follows:

    Implement
        |
        v
    Test
        |
        v
    Verify
        |
        v
    Evidence
        |
        v
    Commit
        |
        v
    Next Sprint

Each sprint should leave the repository in a verified state.

## Common Development Sequence

1. Activate .venv.
2. Start Docker Compose.
3. Verify PostgreSQL and Redis are healthy.
4. Run `alembic upgrade head`.
5. Start FastAPI.
6. Start the Celery worker when background processing is required.
7. Run focused tests.
8. Run the complete regression suite.
9. Run Ruff and mypy.
10. Review git status.
11. Commit verified changes.

## Stopping the Environment

Stop FastAPI:

    Ctrl+C

Stop the Celery worker:

    Ctrl+C

Stop Docker Compose services:

    docker compose down

## Troubleshooting

### PostgreSQL is not ready

Check:

    docker compose ps

Inspect PostgreSQL logs:

    docker compose logs postgres

### Redis is not ready

Check:

    docker compose ps

Inspect Redis logs:

    docker compose logs redis

### Migration problems

Check:

    alembic current

Review migration history:

    alembic history

Do not delete migration files to resolve schema conflicts. Investigate the database and migration state first.

### Celery problems on Windows

Use the solo worker pool:

    celery -A app.workers.celery_app.celery_app worker --loglevel=INFO --pool=solo

### Test database connection problems

Verify Docker services and confirm the test configuration points to:

    image_relevance_test

## Security Notes

- Never commit .env.
- Never commit API keys, passwords, or other secrets.
- Keep production secrets outside source control.
- Use safe placeholders in .env.example.
- Keep application debug disabled by default.
- Do not expose raw internal exceptions to API clients.

## Clean Infrastructure Rebuild

If a completely clean local database is required:

    docker compose down -v
    docker compose up -d
    alembic upgrade head

Warning: docker compose down -v removes Docker volumes and therefore deletes local database data stored in those volumes.

Only use this when destroying local development data is acceptable.

## Healthy Local Setup

A local installation is healthy when:

- .venv activates successfully.
- Dependencies install successfully.
- PostgreSQL and Redis start successfully.
- PostgreSQL reports healthy.
- Redis responds successfully.
- Alembic reaches the current head revision.
- /health returns status: ok.
- /ready reports PostgreSQL and Redis as ok.
- The Celery worker starts when required.
- The complete pytest suite passes.
- Ruff passes.
- Ruff formatting verification passes.
- mypy passes.

This guide should be updated whenever infrastructure, configuration, or the local startup workflow changes.
