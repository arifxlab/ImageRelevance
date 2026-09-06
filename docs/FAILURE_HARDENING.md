# Failure Handling & Hardening Documentation

## Overview

FlyRank Capstone is designed to fail safely when validation, database operations, background processing, or external AI dependencies encounter unexpected conditions.

Sprint 12 introduced production-path hardening across input validation, API edge cases, transaction handling, idempotency, worker failures, and security.

The central principle is:

> A failed operation must not silently appear successful.

## Hardening Areas

The current hardening coverage includes:

- Input validation
- API error handling
- Transaction safety
- Idempotency and duplicate protection
- Background worker failure handling
- Retry behavior
- Security review
- Regression testing
- Static quality checks

## Input Validation

API request schemas use Pydantic validation before application services receive user-controlled values.

Examples include:

- Required strings must not be empty.
- Titles have bounded lengths.
- Job item counts must be greater than zero.
- Idempotency keys have bounded lengths.
- Recommendation limits are constrained between 1 and 100.
- Review decisions must use supported enum values.
- Review reasons are limited to 2,000 characters.
- Vision confidence must be between `0.0` and `1.0`.
- UUID path parameters are validated by FastAPI.

Invalid input is rejected at the API boundary instead of being passed deeper into the system.

## API Error Handling

The API maps expected domain failures to explicit HTTP responses.

Current examples include:

    404 Not Found
    409 Conflict
    422 Unprocessable Entity
    500 Internal Server Error

Examples:

- Missing post → 404
- Missing image → 404
- Missing suggestion → 404
- Invalid suggestion state transition → 409
- Invalid request data → 422
- Unexpected internal failure → 500

Error responses avoid exposing internal database credentials, provider secrets, or implementation details that should remain private.

## Transaction Safety

Database-changing service operations use explicit transaction boundaries.

The general pattern is:

    Begin operation
          |
          v
    Modify database state
          |
       success?
       /      \
     yes       no
      |         |
      v         v
    commit    rollback
                |
                v
              error

Recommendation generation rolls back when an unexpected candidate-processing or persistence failure occurs.

Human review rolls back if the suggestion update and review audit record cannot be completed consistently.

Job creation rolls back when persistence fails.

Worker processing rolls back failed database work before retry or terminal failure handling.

## Recommendation Failure Handling

Recommendation generation can fail because of:

- Missing post embedding
- Missing candidate metadata
- Invalid candidate information
- Database failures
- Unexpected service exceptions

Missing post embeddings produce an explicit validation error.

Candidates without required image IDs or metadata are skipped rather than generating invalid suggestions.

Unexpected failures trigger a transaction rollback so a partially persisted recommendation batch is not presented as successful.

## Human Review Failure Handling

Human review validates the suggestion before changing state.

Failure cases include:

- Suggestion does not exist.
- Decision is invalid.
- Suggestion is already approved.
- Suggestion is already rejected.
- Review persistence fails.

Invalid state transitions return a conflict response.

If review persistence fails after the suggestion status has been changed in memory, the transaction is rolled back. The rollback regression test verifies that the suggestion remains persisted in its original state.

## Job Idempotency

Processing job creation uses an idempotency key.

The database enforces uniqueness for this key.

The application first checks for an existing job. If one does not exist, it creates the new job and commits it.

A race condition is additionally protected by handling the database uniqueness violation:

1. Attempt job creation.
2. Database rejects a duplicate key if another request created the same job concurrently.
3. Roll back the failed transaction.
4. Retrieve the existing job.
5. Return the existing job instead of creating another record.

This prevents duplicate processing jobs for the same idempotency key.

## Background Worker Failures

Image processing is designed to execute through Celery.

The processing worker uses bounded retries.

Current configuration:

    max_retries = 3
    default_retry_delay = 5 seconds

Retryable processing failures are represented by an internal retryable exception.

The worker:

1. Loads the processing job.
2. Starts the job.
3. Executes processing.
4. Commits successful completion.
5. Rolls back failed processing.
6. Logs the failure internally.
7. Retries when retry attempts remain.
8. Marks the job failed after retry exhaustion.

## Safe Failure Messages

Internal exception details should not become public API or job-status messages when they could reveal implementation details.

After retry exhaustion, the worker uses a stable safe failure message:

    Processing job failed after retries.

Detailed exception information is logged internally for debugging while the persisted failure state remains controlled.

## Missing Job Handling

If a worker receives an unknown job ID, the worker raises an explicit error rather than silently reporting success.

When terminal failure handling attempts to update a job that no longer exists, the operation safely returns without creating invalid state.

## Dispatch Failure

Job creation and job dispatch are treated as separate operations.

After a newly created job is committed, the API attempts to dispatch the processing task.

If dispatch fails:

1. The failure is logged.
2. The job is marked failed.
3. A controlled error response is returned.

This prevents the API from reporting a successful processing workflow when task dispatch did not occur.

## Security Review

Sprint 12 included a source-level security review.

The review checked for:

- Hardcoded secrets
- Hardcoded passwords
- API keys
- Debug configuration
- CORS configuration
- Unsafe logging
- Raw SQL execution
- Credential exposure

The application source contains no hardcoded production credentials.

Database connectivity checks use a fixed health query rather than user-controlled SQL.

Logging is used for internal diagnostics and does not intentionally expose secrets.

## Debug Configuration

The application configuration defaults to:

    DEBUG=false

Local development can enable debugging through `.env`.

Production deployments should explicitly configure:

    DEBUG=false

Production credentials and provider API keys must be supplied through secure environment configuration rather than committed files.

## CORS

The application currently does not configure permissive CORS middleware.

If browser-based cross-origin clients are introduced later, allowed origins should be explicitly configured rather than enabling unrestricted origins by default.

## Dependency and Infrastructure Failures

The application depends on:

- PostgreSQL
- Redis
- Celery
- AI providers
- Embedding providers

Readiness checks verify PostgreSQL and Redis connectivity.

The `/ready` endpoint performs:

    PostgreSQL connectivity check
    Redis ping

A dependency failure therefore prevents the service from presenting itself as fully ready.

## Evaluation as a Hardening Tool

Deterministic evaluation fixtures act as regression protection for the mismatch guard and ranking behavior.

The mismatch guard evaluation verifies:

- Subject validation
- Category validation
- Similarity thresholds
- Confidence thresholds
- Boundary behavior

The ranking evaluation verifies:

- Top-ranked relevance
- Precision@1
- Detection of an intentionally incorrect ranking

## Hardening Tests

Sprint 12 added or strengthened regression coverage for:

- API input validation
- Missing resources
- Invalid review transitions
- Transaction rollback
- Recommendation failures
- Job idempotency
- Duplicate protection
- Worker retry behavior
- Worker terminal failure
- Safe failure handling

The full regression suite reached:

    144 passed
    0 failed

## Quality Gates

The project uses multiple automated quality gates.

### Tests

    python -m pytest -q

### Ruff Linting

    ruff check app tests scripts

### Ruff Formatting

    ruff format --check app tests scripts

### Mypy

    python -m mypy app

All Sprint 12 hardening verification gates passed.

## Hardening Principles

The system follows these principles:

1. Validate inputs at the boundary.
2. Fail explicitly instead of silently succeeding.
3. Roll back failed database operations.
4. Make duplicate processing requests safe through idempotency.
5. Bound background retries.
6. Separate internal diagnostic information from public failure messages.
7. Keep secrets outside source code.
8. Verify infrastructure readiness.
9. Test failure paths, not only happy paths.
10. Keep deterministic safety checks separate from probabilistic AI behavior.

## Current Hardening Status

Sprint 12 hardening is complete.

The project has validated API boundaries, transaction-safe services, duplicate protection, bounded worker retries, safe terminal failures, security review coverage, automated regression tests, and static quality gates.

The current hardening implementation establishes a strong capstone-level reliability baseline while leaving a clear path for future production improvements such as authentication, authorization, rate limiting, distributed tracing, structured observability, and deployment-specific security controls.

