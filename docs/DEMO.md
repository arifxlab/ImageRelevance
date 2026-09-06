# Demo Guide

## Overview

This guide provides a repeatable demonstration flow for the FlyRank Capstone — Image Relevance & Auto-Tagging system.

The demo is designed to show the complete engineering path:

    Infrastructure
        |
        v
    Database
        |
        v
    API
        |
        v
    Posts + Images
        |
        v
    Embeddings
        |
        v
    Recommendations
        |
        v
    Mismatch Guard
        |
        v
    Human Review
        |
        v
    Evaluation

The demonstration should use the project's local development environment and deterministic evaluation fixtures where possible.

## Prerequisites

Before starting the demo, verify:

- Python 3.11 is installed.
- Docker Desktop is running.
- PostgreSQL and Redis are available through Docker Compose.
- The virtual environment is active.
- Dependencies are installed.
- `.env` is configured.
- Alembic migrations have been applied.

See `docs/SETUP.md` for the complete environment setup procedure.

## 1. Start Infrastructure

From the project root:

    docker compose up -d

Verify the containers:

    docker compose ps

PostgreSQL should be healthy and Redis should be running.

## 2. Verify Database Migrations

Check the current migration:

    alembic current

Apply pending migrations if necessary:

    alembic upgrade head

The development database is:

    image_relevance

## 3. Start the API

With the virtual environment active:

    uvicorn app.main:app --reload

The API should become available at:

    http://127.0.0.1:8000

The project also exposes interactive API documentation through FastAPI.

## 4. Verify Health

Check the basic health endpoint:

    GET /health

Expected result:

    {
        "status": "ok",
        "service": "flyrank-capstone-image-relevance"
    }

The readiness endpoint verifies the required infrastructure:

    GET /ready

Expected result indicates:

    status: ready
    postgres: ok
    redis: ok

## 5. Start the Worker

Background processing uses Celery with Redis.

On Windows development environments, use the solo worker pool:

    celery -A app.workers.celery_app worker --loglevel=INFO --pool=solo

Keep the worker terminal running during the background-processing portion of the demonstration.

## 6. Demonstrate Posts

Create a post through:

    POST /posts

Example request:

    {
        "title": "Fox Wildlife Story",
        "content": "A wildlife article about a fox in its natural environment."
    }

The API returns a post ID.

The post can then be retrieved through:

    GET /posts/{post_id}

Posts can also be listed through:

    GET /posts

## 7. Demonstrate Images

Images can be inspected through:

    GET /images

Or a specific image:

    GET /images/{image_id}

The image API exposes source information, filename, MIME type, and processing status.

## 8. Demonstrate the AI Pipeline

The AI pipeline conceptually processes an image through:

    Image
      |
      v
    Vision Analysis
      |
      v
    Structured Validation
      |
      v
    Image Metadata
      |
      v
    Image Embedding
      |
      v
    pgvector
      |
      v
    Semantic Search

The important demonstration point is that AI output is not trusted blindly.

Vision responses are validated through the `VisionAnalysis` schema before they are used by downstream application logic.

## 9. Demonstrate Semantic Recommendations

Once a post has an embedding, recommendations can be generated through:

    POST /posts/{post_id}/recommendations

Example request:

    {
        "expected_subject": "fox",
        "expected_category": "wildlife",
        "model": "example-embedding-model",
        "limit": 10
    }

The recommendation service:

1. Retrieves the post embedding.
2. Searches similar image embeddings.
3. Loads candidate image metadata.
4. Evaluates each candidate.
5. Creates recommendation suggestions.
6. Stores the decision and explanation.

Existing recommendations can be inspected with:

    GET /posts/{post_id}/recommendations

## 10. Demonstrate the Mismatch Guard

The mismatch guard is the key safety mechanism.

Current thresholds:

    MIN_SIMILARITY = 0.70
    MIN_CONFIDENCE = 0.70

A candidate can be rejected when:

- Similarity is too low.
- Vision confidence is too low.
- Subject does not match.
- Category does not match.

For example, a candidate classified as `wolf` should not be accepted when the expected subject is `fox`, even if the semantic similarity score is high.

The guard returns a deterministic explanation for the rejection.

## 11. Demonstrate Human Review

A generated suggestion begins in:

    pending

A reviewer can approve it through:

    POST /suggestions/{suggestion_id}/review

Example:

    {
        "decision": "approved",
        "reason": "Image matches the article subject and category."
    }

Or reject it:

    {
        "decision": "rejected",
        "reason": "The candidate does not accurately represent the article."
    }

The allowed state transitions are:

    pending -> approved
    pending -> rejected

Approved and rejected states are terminal.

Every successful review creates an audit record.

## 12. Demonstrate API Edge Cases

The demo should show at least one controlled failure.

Useful examples include:

### Missing resource

Request an unknown UUID:

    GET /posts/{unknown_uuid}

Expected:

    404 Not Found

### Invalid review transition

Review an already-final suggestion.

Expected:

    409 Conflict

### Invalid request

Submit invalid recommendation or review data.

Expected:

    422 Unprocessable Entity

These cases demonstrate that the API rejects invalid operations explicitly.

## 13. Demonstrate Background Jobs

Create a processing job through:

    POST /jobs

Example:

    {
        "idempotency_key": "demo-job-001",
        "total_items": 10
    }

The response includes:

- Job ID
- Status
- Total items
- Processed items
- Failed items
- Retry count
- Error message

Retrieve the job through:

    GET /jobs/{job_id}

Submitting the same idempotency key should resolve to the existing job rather than creating a duplicate processing record.

## 14. Demonstrate Evaluation

Run the mismatch guard evaluation:

    python scripts/evaluate.py

Expected result:

    9/9 cases correct
    Accuracy: 100%
    False positives: 0
    False negatives: 0

Run the ranking evaluation:

    python scripts/evaluate_ranking.py

Expected result:

    3/4 correct top-1 results
    Precision@1: 75%

The ranking dataset intentionally contains one incorrect top-ranked case so the evaluator demonstrates meaningful failure detection.

## 15. Demonstrate Automated Tests

Run the focused evaluation tests:

    python -m pytest tests/test_evaluation.py -q

Run human review tests:

    python -m pytest tests/test_review_service.py -q

Run the complete regression suite:

    python -m pytest -q

The documented Sprint 12 baseline is:

    144 passed
    0 failed

The exact count may increase as later sprints add additional tests.

## 16. Demonstrate Quality Gates

Run Ruff:

    ruff check app tests scripts

Check formatting:

    ruff format --check app tests scripts

Run mypy:

    python -m mypy app

All three checks should complete successfully before presenting the final demonstration.

## 17. Suggested Demo Narrative

A concise presentation can follow this order:

### Problem

Content teams need relevant images for articles, but blindly trusting AI image selection can produce incorrect subject or category matches.

### Solution

The system combines:

- Vision analysis
- Structured validation
- Image and post embeddings
- Semantic similarity search
- Deterministic mismatch protection
- Human review
- Evaluation metrics

### Engineering Highlight

The strongest engineering point is that semantic similarity alone does not determine acceptance.

A candidate must also pass deterministic subject, category, similarity, and confidence checks.

### Reliability Highlight

The system also demonstrates:

- Transaction rollback
- Idempotency
- Bounded worker retries
- Safe failure messages
- API validation
- Explicit error responses
- Automated regression tests

### Evaluation Highlight

The current deterministic fixtures demonstrate:

- Mismatch guard accuracy: 100%
- Ranking Precision@1: 75%

These are system-fixture metrics, not claims of production-scale AI model accuracy.

## 18. Evidence to Capture

For a capstone demonstration, useful evidence includes:

- Docker Compose services running
- `/health` response
- `/ready` response
- Interactive API documentation
- Post creation response
- Image listing
- Recommendation response
- Mismatch rejection explanation
- Human approval or rejection response
- Job creation and status
- Evaluation output
- Full test-suite result
- Ruff result
- Mypy result

Screenshots should show the result clearly without exposing secrets or private credentials.

## 19. Demo Environment Safety

Before recording or presenting:

- Remove real API keys from screenshots.
- Do not expose `.env`.
- Do not expose database passwords.
- Use deterministic demo data where possible.
- Confirm Docker services are healthy.
- Confirm migrations are current.
- Run the regression suite.
- Verify the API is responding correctly.

## 20. Shutdown

After the demonstration:

Stop the FastAPI server with:

    Ctrl+C

Stop the Celery worker with:

    Ctrl+C

Stop Docker services with:

    docker compose down

Do not use destructive volume removal unless a clean database rebuild is intentionally required.

## Current Status

The project has a documented end-to-end demonstration path covering infrastructure, API behavior, semantic recommendations, mismatch protection, human review, background jobs, evaluation, and engineering quality gates.

The demo is designed to communicate both the AI functionality and the reliability engineering behind it.

