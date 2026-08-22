# FlyRank Capstone — Image Relevance & Auto-Tagging

AI Image Understanding & Content Matching Engine.

## Status

?? Sprint 0 — Foundation

## Purpose

A backend AI system that understands an image library, automatically generates
structured image metadata, semantically matches images to article content, and
rejects unsafe or low-confidence recommendations through a mismatch guard.

## Planned Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Redis
- Celery
- Gemini Flash / Ollama
- Embeddings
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
- Measure quality with an evaluation dataset.

## Project Scope

The initial corpus will contain approximately 50 licensed-free images
covering a small number of animal categories.

## Development

This project is being built incrementally through documented engineering
sprints. Each sprint must be implemented, tested, verified, documented, and
committed before the next sprint begins.

## License

MIT
