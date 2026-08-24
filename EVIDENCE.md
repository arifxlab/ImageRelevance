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

## Sprint 1 ï¿½ Design Evidence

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

## Sprint 2 — Infrastructure Evidence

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

## Sprint 3 — Database Verification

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
