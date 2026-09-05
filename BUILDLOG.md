# BUILD LOG

## Project

FlyRank Capstone ï¿½ Image Relevance & Auto-Tagging

## Development Rules

- Build incrementally through defined sprints.
- Keep AI assistance transparent.
- Record significant AI-assisted decisions and corrections.
- Verify behavior with tests and real command output.
- Do not mark requirements complete without evidence.

## Sprint 0 ï¿½ Foundation

### Completed

- Created dedicated project repository.
- Initialized Git.
- Configured Python 3.11 virtual environment.
- Created repository .gitignore.
- Created layered application structure.
- Created test, data, and documentation directories.
- Added required submission-pack files.
- Added MIT license.

### AI Assistance

AI assistance is being used for project planning, architecture guidance,
implementation guidance, debugging, and documentation.

All generated work is reviewed, executed, tested, and understood before being
accepted into the project.

### Current Status

Sprint 0 is in progress.

## Sprint 6 ï¿½ Image Embeddings

**Status:** COMPLETE

Implemented image/caption embedding infrastructure, pgvector persistence, cosine similarity search, model filtering, and controlled embedding-provider failure handling.

Verification completed with focused embedding repository/service tests and the complete regression suite.

## Sprint 10 â€” Human Review

**Status:** COMPLETE

Implemented the human review workflow for recommendation suggestions.

### Completed

- Added deterministic suggestion review state transitions.
- Added PostgreSQL review repository.
- Added human review service.
- Added `POST /suggestions/{suggestion_id}/review` API.
- Added approval and rejection handling.
- Added invalid transition protection.
- Added missing suggestion handling.
- Added optional reviewer reason support.
- Added persistent review audit records.
- Registered the review router in FastAPI.
- Verified the review endpoint through OpenAPI.
- Added focused review tests.

### Verification

Focused review suite:

```text
22 passed
# Sprint 11 — Evaluation

Implemented the evaluation layer for Image Relevance & Auto-Tagging.

Completed:

- Added a 9-case labeled mismatch-guard evaluation dataset.
- Added a production guard evaluation script.
- Added false-positive and false-negative analysis.
- Added a 4-query labeled ranking dataset.
- Added a true Precision@1 ranking evaluator.
- Added evaluation regression tests.
- Added README evaluation metrics and commands.
- Verified Sprint 11 evaluation behavior and quality gates.

Results:

- Guard evaluation: 9/9 correct, 100% accuracy.
- Guard false positives: 0.
- Guard false negatives: 0.
- Ranking Precision@1: 75% (3/4).
- Evaluation tests: 9 passed.
- Full regression suite: 126 passed.
- Sprint 11 Ruff checks: clean.
- Sprint 11 formatting checks: clean.

The ranking dataset intentionally contains one negative case so the evaluator demonstrates detection of an incorrect top-ranked recommendation.


# Sprint 12 — Hardening

## Hardening Work

Sprint 12 focused on production hardening across validation, error handling, transactions, idempotency, workers, security, and regression coverage.

### Completed

- Added API input validation and boundary tests.
- Hardened API error handling and safe internal-error responses.
- Added recommendation transaction rollback protection.
- Hardened worker transaction and retry failure handling.
- Verified processing-job idempotency and duplicate protection.
- Added recommendation API edge-case tests.
- Added worker malformed-ID and exhausted-retry tests.
- Added review transaction rollback regression coverage.
- Changed the application debug default to False.
- Performed a source-level security review.
- Added minimal mypy configuration for untyped third-party dependencies.

## Verification

- Focused API hardening tests: 26 passed
- Worker tests: 7 passed
- Full regression suite: 142 passed
- Ruff check: clean
- Ruff format check: clean
- Mypy: no issues found

## Outcome

Sprint 12 hardening requirements are complete.

The project now has stronger validation, transaction safety, failure handling, duplicate protection, security defaults, and automated regression coverage.

Next sprint: Sprint 13 — Documentation.

