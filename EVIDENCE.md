# EVIDENCE

## FlyRank Capstone Definition of Done

Evidence will be added continuously as each requirement is completed.

## AI Processing

- [ ] Schema-valid vision output
- [ ] Low-confidence images flagged
- [ ] Background image processing
- [ ] Retry behavior
- [ ] AI cost tracking

## Matching System

- [ ] Image embeddings
- [ ] Post embeddings
- [ ] Semantic ranking
- [ ] Equivalent-concept matching

## Safety Layer

- [ ] Mismatch guard
- [ ] Incorrect recommendation rejection
- [ ] Human-readable rejection reason
- [ ] No-confident-match behavior

## Backend

- [ ] Database models
- [ ] Required indexes
- [ ] API validation
- [ ] Review workflow
- [ ] Automated tests

## Evaluation

- [ ] Labeled evaluation dataset
- [ ] Top-1 precision measured
- [ ] Evaluation result documented

## Quality & Documentation

- [ ] README complete
- [ ] Architecture diagram
- [ ] capstone.yaml complete
- [ ] BUILDLOG maintained
- [ ] .env.example complete
- [ ] All acceptance probes verified

## Sprint 1 � Design Evidence

### Problem + Scope + Non-Goals
Evidence: `docs/ARCHITECTURE.md` sections 1 and 11.

### Architecture
Evidence: `docs/ARCHITECTURE.md` sections 2 and 8.
Architecture diagram: `docs/ARCHITECTURE_DIAGRAM.md`.

### Database Design
Evidence: `docs/ARCHITECTURE.md` section 6.
Database design covers images, metadata, posts, embeddings, suggestions,
reviews, processing jobs, and AI call records.

### Image Metadata Schema
Evidence: `docs/ARCHITECTURE.md` section 3.
Structured vision output is represented by validated image metadata.

### API Design
Evidence: `docs/ARCHITECTURE.md` section 14.
Image, post, recommendation, review, job, health, and readiness endpoints
are defined.

### Matching Strategy
Evidence: `docs/ARCHITECTURE.md` section 4.
Post and image embeddings are compared through semantic similarity and ranked.

### Mismatch Guard Rules
Evidence: `docs/ARCHITECTURE.md` section 5.
The guard combines similarity, subject, category, and confidence rules and
produces an explicit decision and explanation.

### Architecture Diagram
Evidence: `docs/ARCHITECTURE_DIAGRAM.md`.
The diagram shows API, application, domain, infrastructure, AI providers,
PostgreSQL/pgvector, Redis, Celery, and background processing.

### Sprint 1 Verification
Status: Design requirements completed.
Implementation begins in Sprint 2 only after this sprint is committed.

## Sprint 2 � Infrastructure Evidence

### FastAPI
Evidence:
- FastAPI application imports successfully.
- `/health` returned a successful health response.
- `/ready` returned PostgreSQL and Redis as healthy.

### PostgreSQL
Evidence:
- Docker Compose PostgreSQL container reported healthy.
- `pg_isready` reported that PostgreSQL was accepting connections.
- FastAPI readiness check successfully executed `SELECT 1`.

### Redis
Evidence:
- Docker Compose Redis container reported healthy.
- Redis `PING` returned `PONG`.
- FastAPI readiness check successfully connected to Redis.

### Celery
Evidence:
- Celery application loaded successfully.
- Broker configured as Redis.
- Result backend configured as Redis.
- Direct Redis broker connectivity returned `True`.

### Docker Compose
Evidence:
- `docker compose config` completed successfully.
- PostgreSQL and Redis services started successfully.
- Both services reported healthy.

### Configuration
Evidence:
- Environment-based settings loaded through Pydantic Settings.
- `.env` is local-only.
- `.env.example` contains placeholder configuration.

### Health Checks
Evidence:
- `GET /health` returned application health.
- `GET /ready` verified PostgreSQL and Redis connectivity.

### Sprint 2 Verification
Status: Infrastructure requirements completed.
All Sprint 2 services and checks verified successfully.

## Sprint 3 � Database Verification

### Migration
Command:
alembic upgrade head

Result:
992f2ea89113 (head)

### Schema verification
Command:
alembic check

Result:
No new upgrade operations detected.

### PostgreSQL tables
Verified:
- ai_call_records
- images
- posts
- embeddings
- image_metadata
- image_tags
- suggestions
- reviews

### Vector storage
Verified:
embeddings.vector -> PostgreSQL vector

### Foreign keys
Verified:
- embeddings.image_id -> images.id
- embeddings.post_id -> posts.id
- image_metadata.image_id -> images.id
- image_tags.image_metadata_id -> image_metadata.id
- suggestions.post_id -> posts.id
- suggestions.image_id -> images.id
- reviews.suggestion_id -> suggestions.id

Status: PASS

## Sprint 5 � Batch Processing

### Processing Job State Model
Implemented:
- PENDING
- QUEUED
- PROCESSING
- COMPLETED
- FAILED

Verification:
- Job status tests: 2 passed.

### Processing Job Persistence
Created:
- processing_jobs PostgreSQL table
- UUID primary key
- status
- total_items
- processed_items
- failed_items
- retry_count
- error_message
- created_at
- updated_at

### Migration
Command:
alembic upgrade head

Result:
baad9987045e (head)

### PostgreSQL Verification
Command:
\d processing_jobs

Result:
- processing_jobs table exists.
- UUID primary key verified.
- Progress counters verified.
- Retry counter verified.
- Failure message field verified.
- Timestamp fields verified.

### Schema Verification
Command:
alembic check

Result:
No new upgrade operations detected.

Status: PASS

### Idempotency Protection

Implemented:
- Idempotency key on processing jobs.
- Maximum key length: 255 characters.
- Database-level unique constraint:
  uq_processing_jobs_idempotency_key
- Existing jobs are migrated with deterministic legacy keys.
- Duplicate job keys are rejected by the database.

Migration:
- 7afca067a44f_add_job_idempotency_key.py

Verification:
- lembic upgrade head -> 7afca067a44f (head)
- lembic check -> No new upgrade operations detected.
- PostgreSQL unique constraint verified.

### Test Suite Verification

Command:
python -m pytest -q

Result:
23 passed

Idempotency tests:
- Different idempotency keys accepted.
- Duplicate idempotency keys rejected.

Test environment:
- pytest-asyncio configured with session-scoped event loop.
- Windows asyncpg event-loop lifecycle verified.

Status: PASS

## Sprint 6 � Image Embeddings

**Status:** COMPLETE

### Implemented

- Added EmbeddingProvider abstraction.
- Added embedding-specific provider failure exceptions.
- Added EmbeddingService.embed_caption().
- Added validation for empty captions.
- Added validation for empty provider vectors.
- Added validation for non-numeric vectors.
- Added embedding persistence repository support.
- Added image embedding listing with model filtering.
- Added pgvector cosine-distance similarity search.
- Added model filtering to vector search.
- Added embedding failure propagation.

### Verification

- Embedding repository tests: 8 passed.
- Embedding service tests: 5 passed.
- Full regression suite: PASS.
- PostgreSQL pgvector extension verified: 0.8.6.
- Python pgvector package verified: 0.5.0.

### Acceptance Evidence

The vector-search test uses the real PostgreSQL/pgvector database and verifies that the nearest image embedding is returned first using cosine distance.

Failure-handling tests verify that empty vectors, invalid vectors, and provider-unavailable errors are rejected or propagated correctly.


## Sprint 7 � Post Embeddings

**Status:** COMPLETE

### Implemented

- Added EmbeddingService.embed_post().
- Added post-content validation before embedding generation.
- Reused the embedding provider abstraction for post embeddings.
- Added post embedding persistence through the embedding repository.
- Added post embedding creation with model and vector dimensions.
- Added retrieval of persisted post embeddings.
- Added cosine similarity scoring for image candidates.
- Added ranked candidate retrieval using pgvector cosine distance.
- Added model filtering during candidate retrieval.

### Verification

- Post embedding service tests: PASS.
- Post embedding repository tests: 9 passed.
- Full regression suite: 61 passed.
- PostgreSQL pgvector extension verified: 0.8.6.
- Python pgvector package verified: 0.5.0.

### Semantic Matching Evidence

Post embeddings are generated from post content and persisted in PostgreSQL.

Image candidate retrieval uses pgvector cosine distance and converts the
distance into a similarity score using:

similarity = 1.0 - cosine_distance

Candidates are ordered by cosine distance ascending, ensuring the most
semantically similar image is ranked first.

### Failure Handling

Embedding generation rejects:
- Empty post content.
- Empty provider vectors.
- Non-numeric provider vectors.

Provider-unavailable errors are propagated without being silently converted
into successful embeddings.

### Regression Verification

Command:

python -m pytest -q

Result:

61 passed

Status: PASS

## Sprint 8 � Mismatch Guard

**Status:** COMPLETE

### Implemented

- Added deterministic mismatch-guard domain service.
- Added similarity threshold of  .70.
- Added vision confidence threshold of  .70.
- Added case-insensitive subject validation.
- Added case-insensitive category validation.
- Added human-readable rejection reasons.
- Candidates are accepted only when similarity, confidence, subject,
  and category checks all pass.
- Low-confidence candidates are rejected.
- No-confident-match behavior rejects candidates instead of guessing.

### Verification

Command:
python -m pytest tests\test_mismatch_guard.py -q

Result:
9 guard tests passed.

Command:
python -m ruff check app\domain\mismatch_guard.py tests\test_mismatch_guard.py

Result:
All checks passed.

Command:
python -m mypy app\domain\mismatch_guard.py

Result:
Success: no issues found in 1 source file.

Command:
python -m pytest -q

Result:
70 passed.

### Acceptance Evidence

The Fox/Wolf rejection test verifies that a high-similarity image classified
as wolf is rejected when the expected subject is ox.

Low similarity and low vision confidence are independently rejected.

Subject and category comparisons are case-insensitive to avoid unnecessary
false mismatches caused by capitalization.

The guard returns an explicit human-readable explanation for every rejection.

Status: PASS

## Sprint 9 — Recommendation Engine

**Status:** COMPLETE

### Implemented

- Added recommendation service for matching posts to image candidates.
- Reused PostgreSQL/pgvector cosine-similarity search for semantic ranking.
- Added model-aware image candidate retrieval.
- Added image metadata lookup for vision-derived subject/category/confidence.
- Integrated the deterministic mismatch guard.
- Added suggestion persistence through the suggestion repository.
- Added recommendation request/response schemas.
- Added `POST /posts/{post_id}/recommendations`.
- Added `GET /posts/{post_id}/recommendations`.
- Added post existence validation with explicit 404 responses.
- Added validation for recommendation parameters.
- Added rejection explanations for semantic, confidence, subject, and category mismatches.

### Verification

Ruff:

```text
python -m ruff check app\main.py app\api\recommendations.py app\schemas\recommendation.py app\services\recommendation_service.py

All checks passed.

## Sprint 10 — Human Review

**Status:** COMPLETE

### Review State Machine

Implemented deterministic suggestion review states:

- `pending`
- `approved`
- `rejected`

Allowed transitions:

- pending → approved
- pending → rejected

Terminal-state protection:

- approved → rejected is rejected
- rejected → approved is rejected
- approved and rejected remain terminal

### Review Repository

Implemented PostgreSQL persistence for human review records.

Repository operations:

- Create review
- Retrieve review by ID
- List reviews for a suggestion
- Configurable result limits

### Review Service

Implemented human review application service.

Evidence:

- Existing suggestions can be approved.
- Existing suggestions can be rejected.
- Missing suggestions return a controlled error.
- Invalid state transitions are rejected.
- Successful decisions update suggestion status.
- Successful decisions create an associated review audit record.

### Review API

Added:

`POST /suggestions/{suggestion_id}/review`

Request supports:

- Decision
- Optional reviewer reason

Response includes:

- Suggestion ID
- Updated suggestion status
- Review ID
- Review decision
- Review reason

HTTP behavior:

- `200` for successful approval/rejection.
- `404` when the suggestion does not exist.
- `409` for invalid state transitions.
- `422` for invalid decision values.

### Audit Trail

Verified through an API integration test that a human review decision creates
a persistent PostgreSQL `reviews` record containing:

- Suggestion ID
- Decision
- Reviewer reason

### API Registration

OpenAPI verification confirmed:

`/suggestions/{suggestion_id}/review`

is registered in the FastAPI application.

### Verification

Focused review test suite:

```text
22 passed
# Sprint 11 � Evaluation

## 11.1 Labeled Guard Dataset

Created data/evaluation/dataset.json containing 9 deterministic labeled cases covering:

- Correct subject/category matches
- Subject mismatches
- Category mismatches
- Low similarity
- Low vision confidence
- Similarity threshold boundary
- Invalid similarity boundary

## 11.2 Guard Evaluation

Created scripts/evaluate.py to execute the labeled dataset against the production mismatch_guard.

Result:

- Total cases: 9
- Correct: 9
- Incorrect: 0
- Accuracy: 100%
- Predicted matches: 3
- True positives: 3
- False positives: 0
- False negatives: 0

## 11.3 Ranking Evaluation

Created data/evaluation/ranking_dataset.json with 4 labeled ranking queries.

Created scripts/evaluate_ranking.py to calculate true Precision@1.

Result:

- Total queries: 4
- Top-1 correct: 3
- Top-1 incorrect: 1
- Precision@1: 75%

The incorrect ox-second case is intentionally included as a negative evaluation case to verify that the evaluator detects an incorrect top-ranked result.

## 11.4 Evaluation Regression Tests

Created 	ests/test_evaluation.py covering:

- Dataset loading
- Guard evaluation correctness
- Guard precision calculation
- False-positive detection
- Ranking dataset loading
- Precision@1 calculation
- Incorrect top-1 detection

Focused evaluation suite:

9 passed

Full regression suite:

126 passed

## 11.5 Quality Verification

Sprint 11 evaluation files were verified with:

- Ruff check: clean
- Ruff format check: clean
- pytest evaluation suite: 9 passed
- Full pytest regression suite: 126 passed

The evaluation metrics are based on small deterministic labeled fixtures and are intended to validate system behavior and regression detection rather than represent production-scale model accuracy.

