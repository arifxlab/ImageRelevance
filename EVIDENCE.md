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
