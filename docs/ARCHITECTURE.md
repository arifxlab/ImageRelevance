# System Architecture

## 1. Overview

FlyRank Capstone — Image Relevance & Auto-Tagging is a backend AI system that understands an image library, generates structured image metadata, creates semantic embeddings, matches images to article content, applies mismatch safeguards, and supports human review.

The system is designed around a layered architecture:

```text
Client
  |
  v
FastAPI API
  |
  +--------------------+
  |                    |
  v                    v
Services           Repositories
  |                    |
  v                    v
AI Providers       PostgreSQL + pgvector
  |
  +--------------------+
  |
  v
Background Workers
  |
  +------> Redis
  |
  +------> Celery
```

## 2. Technology Stack

- Python 3.11
- FastAPI
- Pydantic
- SQLAlchemy Async
- Alembic
- PostgreSQL
- pgvector
- Redis
- Celery
- Docker Compose
- Vision AI provider abstraction
- Embedding provider abstraction
- pytest
- pytest-asyncio
- Ruff
- mypy

## 3. Architectural Layers

### API Layer

Located in `app/api/`.

Responsibilities:

- Accept HTTP requests
- Validate request payloads
- Resolve database sessions
- Call application services and repositories
- Convert domain/service failures into controlled HTTP responses
- Return typed Pydantic responses

API routes do not directly call AI providers.

### Schema Layer

Located in `app/schemas/`.

Responsibilities:

- Validate incoming API payloads
- Define response contracts
- Enforce field lengths and numeric boundaries
- Represent structured AI analysis

### Service Layer

Located in `app/services/`.

Responsibilities:

- Coordinate application workflows
- Manage transactions
- Invoke repositories
- Coordinate AI processing
- Apply business rules
- Handle retry/failure behavior where appropriate

### Repository Layer

Located in `app/repositories/`.

Responsibilities:

- Encapsulate database access
- Create, retrieve, and list persistent entities
- Execute semantic vector searches
- Keep SQL/database operations outside API handlers

### Domain Layer

Located in `app/domain/`.

Responsibilities:

- Represent business rules and state transitions
- Evaluate mismatch-guard decisions
- Manage job and review state transitions

### Worker Layer

Located in `app/workers/`.

Responsibilities:

- Execute slow background processing
- Run Celery tasks
- Handle retryable failures
- Persist safe failure states
- Prevent internal exception details from becoming persisted user-facing errors

## 4. Core Data Flow

### Image Understanding

```text
Image
  |
  v
Image registration
  |
  v
Background processing job
  |
  v
Vision AI
  |
  v
Structured metadata
  |
  v
Embedding generation
  |
  v
PostgreSQL + pgvector
```

The vision provider is accessed through an abstraction so the application is not tightly coupled to a single AI vendor.

## 5. Post Matching

```text
Post
  |
  v
Post embedding
  |
  v
pgvector similarity search
  |
  v
Candidate images
  |
  v
Vision metadata lookup
  |
  v
Mismatch Guard
  |
  +---- rejected candidate
  |
  +---- accepted candidate
             |
             v
        Suggestion record
```

The recommendation pipeline checks:

- Semantic similarity
- Vision confidence
- Expected subject
- Expected category

Candidates that fail the guard are persisted with a rejected decision and an explanation.

## 6. Mismatch Guard

The mismatch guard is a deterministic business-rule layer between semantic retrieval and recommendation output.

Current thresholds:

- Minimum similarity: 0.70
- Minimum vision confidence: 0.70

The guard rejects candidates when:

- Similarity is below the threshold
- Vision confidence is below the threshold
- Subject does not match
- Category does not match

This prevents semantic similarity alone from being treated as sufficient evidence.

## 7. Human Review

Human review operates on suggestion records.

Current workflow:

```text
PENDING
  |
  +----> APPROVED
  |
  +----> REJECTED
```

Approved and rejected states are terminal.

Each review records:

- Suggestion ID
- Decision
- Optional reason
- Creation timestamp

This provides an audit trail for human decisions.

## 8. Background Processing

Slow processing is handled through Celery.

> **Current status:** the worker runs the full job lifecycle (start, complete, retry, fail) but does not call a vision or embedding model yet. No concrete AI provider is included in this repository.

```text
API
 |
 v
Processing Job
 |
 v
Redis / Celery
 |
 v
Worker
 |
 +----> success
 |
 +----> retryable failure
 |
 +----> exhausted retries
             |
             v
        safe failed state
```

Processing jobs support idempotency keys and use a database uniqueness constraint to prevent duplicate job records.

Worker failures are handled with bounded retries. After retries are exhausted, the job receives a safe public error message rather than the internal exception details.

## 9. Persistence

PostgreSQL is the primary relational store.

pgvector is used for semantic embeddings and similarity search.

Alembic manages database schema migrations.

The application uses asynchronous SQLAlchemy sessions for database access.

Transactions are explicitly committed on successful workflows and rolled back when failures occur.

## 10. Caching and Task Infrastructure

Redis is used as infrastructure for asynchronous processing.

Celery uses Redis as its broker/result infrastructure.

AI-heavy operations are designed to execute outside synchronous API request handling.

## 11. API Design

### Images

**GET /images**

List registered images.
Supports a bounded limit query parameter.

**GET /images/{image_id}**

Return an image by UUID.
Returns HTTP 404 when the image does not exist.

### Posts

**POST /posts**

Create a post.
Validates title and content.

**GET /posts**

List posts.
Supports a bounded limit query parameter.

**GET /posts/{post_id}**

Return a post by UUID.
Returns HTTP 404 when the post does not exist.

### Recommendations

**POST /posts/{post_id}/recommendations**

Generate ranked image suggestions for a post.
Validates expected subject, expected category, model, and result limit.
Applies semantic matching and the mismatch guard.

**GET /posts/{post_id}/recommendations**

Return existing suggestions for a post.

### Reviews

**POST /suggestions/{suggestion_id}/review**

Approve or reject a suggestion.
Accepts an optional review reason.
Returns HTTP 404 for a missing suggestion.
Returns HTTP 409 for an invalid suggestion state transition.

### Jobs

**POST /jobs**

Create or retrieve a processing job using an idempotency key.
Dispatches newly created jobs to background processing.

**GET /jobs/{job_id}**

Return processing-job status and progress.
Returns HTTP 404 when the job does not exist.

### Health

**GET /health**

Basic application health endpoint.

**GET /ready**

Verifies required PostgreSQL and Redis infrastructure dependencies.

## 12. API Validation Rules

Request validation is handled by Pydantic.

Important constraints include:

- Job idempotency key: 1–255 characters
- Job total items: greater than 0
- Post title: 1–255 characters
- Post content: non-empty
- Recommendation subject: 1–255 characters
- Recommendation category: 1–100 characters
- Recommendation model: 1–255 characters
- Recommendation limit: 1–100
- Review reason: maximum 2000 characters

Invalid request payloads return controlled HTTP 422 responses.

## 13. Error Handling

The application follows several error-handling principles:

- Missing resources return HTTP 404.
- Invalid state transitions return HTTP 409.
- Invalid request payloads return HTTP 422.
- Unexpected API failures return safe generic HTTP 500 responses.
- Internal exceptions are logged server-side where appropriate.
- Worker failures use bounded retry behavior.
- Internal exception details are not persisted as public job failure messages.

## 14. Security Principles

The application follows these security principles:

- No hardcoded application secrets.
- AI credentials are loaded through configuration.
- Production debug defaults to disabled.
- Request data is validated at the API boundary.
- Database access uses SQLAlchemy query construction or fixed SQL where required.
- Internal exception details are not exposed through hardened API responses.
- CORS is not enabled by default.

## 15. Evaluation Architecture

The evaluation system contains two separate concerns.

### Mismatch Guard Evaluation

`data/evaluation/dataset.json` contains deterministic labeled cases for guard behavior.

The evaluation verifies:

- Correct matches
- Subject mismatches
- Category mismatches
- Low similarity
- Low confidence
- Boundary thresholds

Sprint 11 result:

- 9 cases
- 100% guard accuracy
- 0 false positives
- 0 false negatives

### Ranking Evaluation

`data/evaluation/ranking_dataset.json` contains labeled ranking queries.

`scripts/evaluate_ranking.py` measures true Precision@1.

Sprint 11 result:

- 4 queries
- 3 correct top-1 results
- 75% Precision@1

The fixtures are deterministic regression datasets and are not presented as production-scale model accuracy.

## 16. Quality and Testing

The project uses:

- pytest
- pytest-asyncio
- Ruff
- mypy

The complete regression suite currently contains 144 passing tests.

Hardening tests cover:

- Input validation
- API edge cases
- Transaction rollback
- Idempotency
- Worker retry behavior
- Safe failure persistence
- Review state transitions
- Recommendation failure handling

## 17. Project Structure

```text
app/
├── api/
├── core/
├── db/
├── domain/
├── models/
├── repositories/
├── schemas/
├── services/
└── workers/

data/
└── evaluation/

docs/
└── ARCHITECTURE.md

scripts/
├── evaluate.py
└── evaluate_ranking.py

tests/
└── regression and unit tests

alembic/
└── database migrations
```

## 18. Architectural Principles

The project follows these core principles:

- Validate external input at the boundary.
- Keep API handlers thin.
- Keep database access inside repositories.
- Keep business rules inside domain/services.
- Keep AI providers behind abstractions.
- Run slow AI workloads asynchronously.
- Never blindly trust AI output.
- Use deterministic guards to reject unsafe recommendations.
- Record human review decisions for auditability.
- Make background processing idempotent.
- Roll back failed database transactions.
- Measure system behavior with deterministic evaluation datasets.
- Keep ranking quality separate from safety validation.
- Avoid exposing internal implementation details through public errors.
