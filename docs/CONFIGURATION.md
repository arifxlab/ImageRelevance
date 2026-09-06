# Configuration Guide

## Overview

FlyRank Capstone loads runtime configuration from environment variables. Local development uses a .env file, while .env.example provides safe configuration templates for new environments.

## Configuration Variables

| Variable | Example | Purpose |
|---|---|---|
| `APP_NAME` | `flyrank-capstone-image-relevance` | Application name exposed by the service. |
| `APP_ENV` | `development` | Runtime environment name. |
| `DEBUG` | `true` | Enables or disables application debug mode. |
| `DATABASE_URL` | `postgresql+asyncpg://postgres:postgres@localhost:5432/image_relevance` | Async PostgreSQL connection string. |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection used by the application. |
| `CELERY_BROKER_URL` | `redis://localhost:6379/1` | Redis database used as the Celery broker. |
| `CELERY_RESULT_BACKEND` | `redis://localhost:6379/2` | Redis database used for Celery task results. |
| `AI_PROVIDER` | `gemini` | Selects the configured vision/AI provider. |
| `AI_API_KEY` | `replace_me` | API credential for the configured AI provider. |
| `AI_MODEL` | `gemini-flash` | AI model identifier. |
| `EMBEDDING_MODEL` | `replace_me` | Embedding model identifier. |
| `AI_MAX_CALLS_PER_JOB` | `100` | Maximum AI calls allowed for a processing job. |
| `AI_MAX_ESTIMATED_COST` | `0` | Maximum estimated AI cost allowed for a processing job. |
| `LOG_LEVEL` | `INFO` | Application logging level. |

## Local Environment Setup

Create the local environment file from the repository template:

    Copy-Item .env.example .env

Edit .env with local values appropriate for the development environment.

The repository template intentionally uses placeholder values for credentials and provider-specific settings.

## Database Configuration

The default development database URL points to PostgreSQL on localhost:

    postgresql+asyncpg://postgres:postgres@localhost:5432/image_relevance

The application uses SQLAlchemy's asynchronous PostgreSQL driver through `asyncpg`.

Database schema changes are managed with Alembic.

Apply migrations with:

    alembic upgrade head

## Redis Configuration

The project separates Redis responsibilities across logical databases:

- Redis database `0` — application Redis connection.
- Redis database `1` — Celery broker.
- Redis database `2` — Celery result backend.

This separation keeps application caching/task transport concerns logically distinct while using the same Redis service during local development.

## AI Configuration

The current example configuration uses:

    AI_PROVIDER=gemini
    AI_API_KEY=replace_me
    AI_MODEL=gemini-flash

Replace the placeholder API key with a valid provider credential when an external AI provider is required.

Never commit a real API key to source control.

## Embedding Configuration

The embedding model is configured independently:

    EMBEDDING_MODEL=replace_me

The embedding provider abstraction allows the application architecture to remain independent from a specific embedding implementation.

## AI Usage Limits

The project includes per-job AI usage controls:

    AI_MAX_CALLS_PER_JOB=100
    AI_MAX_ESTIMATED_COST=0

`AI_MAX_CALLS_PER_JOB` limits the number of AI calls permitted for a job.

`AI_MAX_ESTIMATED_COST` provides a configured estimated-cost ceiling.

These controls support predictable AI usage and cost-aware processing.

## Logging

Logging is controlled through:

    LOG_LEVEL=INFO

Use an appropriate logging level for the environment. Production deployments should avoid unnecessarily verbose logging.

## Security Rules

- Never commit .env.
- Never commit real API keys or passwords.
- Keep credentials outside source control.
- Use placeholder values in .env.example.
- Debug is disabled by default in the application configuration.
- Review environment variables before deployment.
- Do not expose secrets through logs or API responses.

## Development vs Production

The example configuration is intended for local development.

Production deployments should provide configuration through a secure environment or secret-management mechanism rather than committing production credentials to the repository.

Production infrastructure may also require different database, Redis, AI provider, embedding, logging, and cost-control values.

## Configuration Verification

After changing configuration:

1. Start PostgreSQL and Redis.
2. Start the application.
3. Verify `/health`.
4. Verify `/ready`.
5. Run the relevant tests.
6. Confirm that no credentials are exposed in logs or API responses.

## Source of Truth

The authoritative template for supported environment variables is `.env.example`. The application settings implementation in `app/core/config.py` is the authoritative source for runtime defaults and parsing behavior.

