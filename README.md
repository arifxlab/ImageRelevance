# FlyRank Capstone — Image Relevance & Auto-Tagging

AI Image Understanding & Content Matching Engine.

## Status

Sprint 15 - Final audit in progress.

## Purpose

A backend AI system that understands an image library, automatically generates
structured image metadata, semantically matches images to article content, and
rejects unsafe or low-confidence recommendations through a mismatch guard.

## Stack

- Python
- FastAPI
- PostgreSQL
- pgvector
- SQLAlchemy
- Alembic
- Redis
- Celery
- Vision AI abstraction
- Embedding provider abstraction
- Pydantic
- pytest
- Ruff
- mypy
- Docker Compose

## Core Principles

- Never blindly trust AI output.
- Validate structured AI responses at the boundary.
- Run slow AI workloads asynchronously.
- Track AI usage and cost.
- Use semantic similarity for matching.
- Reject incorrect recommendations when confidence is insufficient.
- Measure quality with labeled evaluation datasets.
- Keep ranking evaluation separate from safety/guard validation.

## System Capabilities

- Image metadata extraction
- Structured vision analysis
- Image embeddings
- Semantic image-to-post matching
- Similarity-based recommendation generation
- Subject and category mismatch detection
- Confidence and similarity thresholds
- Human review workflow
- Evaluation and ranking metrics
- Audit-friendly suggestion and review records

## Evaluation

Sprint 11 introduced deterministic labeled evaluation fixtures for validating
the production mismatch guard and recommendation ranking behavior.

### Mismatch Guard Evaluation

- Dataset size: 9 labeled cases
- Accuracy: 100% (9/9)
- False positives: 0
- False negatives: 0
- Boundary threshold cases included
- Subject, category, similarity, and confidence failures included

### Ranking Evaluation

- Dataset size: 4 labeled ranking queries
- Precision@1: 75% (3/4)
- One intentionally negative ranking case is included to verify that the
  evaluator detects an incorrect top-ranked image.

These metrics are based on small deterministic evaluation fixtures and are
intended to validate system behavior and regression detection. They are not
claims of production-scale model accuracy.

## Project Scope

The initial corpus will contain approximately 50 licensed-free images
covering a small number of animal categories.

## Development

This project is being built incrementally through documented engineering
sprints. Each sprint must be implemented, tested, verified, documented, and
committed before the next sprint begins.

## Quality Gates

The project uses automated quality checks including:

- pytest regression tests
- Ruff linting
- Ruff formatting
- mypy static type checking

Sprint 11 evaluation tests pass as part of the full regression suite.

## Evaluation Commands

Run the mismatch guard evaluation:

    python scripts/evaluate.py

Run the ranking evaluation:

    python scripts/evaluate_ranking.py

Run the evaluation regression tests:

    python -m pytest tests/test_evaluation.py -q

Run the complete test suite:

    python -m pytest -q

## License

MIT