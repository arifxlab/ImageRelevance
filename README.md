# Image Relevance & Auto-Tagging

**A backend that matches images to articles, and rejects matches that only look right.**

Vector similarity alone will happily return a wolf for an article about foxes. This service ranks candidates with pgvector, passes each one through a deterministic mismatch guard, and records the result for human review.

**Stack:** Python 3.11 · FastAPI · PostgreSQL + pgvector · SQLAlchemy 2 (async) · Alembic · Celery · Redis

## What is implemented

| Area | Status |
|---|---|
| Post and image storage, pgvector cosine search, ranked suggestions | ✅ Implemented |
| Mismatch guard on similarity, confidence, subject and category | ✅ Implemented |
| Human review with one-way state transitions | ✅ Implemented |
| Job API with idempotency keys, Celery dispatch, bounded retries | ✅ Implemented |
| Validation of structured vision output, embedding service | ✅ Implemented and tested against the provider interfaces |
| Vision and embedding model integrations | 🟡 Interfaces only. No concrete provider ships in this repo |
| Worker that analyses images | 🟡 The task runs the job lifecycle but does not call a model yet |

Because no model provider is included, the demo and tests use seeded metadata and vectors.

## How matching works

```mermaid
flowchart LR
    Post["Post embedding"] --> Search["pgvector<br/>cosine search"]
    Images[("Image embeddings<br/>+ metadata")] --> Search
    Search --> Guard{"Mismatch guard"}
    Guard -->|"accepted"| S["Suggestion"]
    Guard -->|"rejected + reason"| S
    S --> Review["Human review<br/>approve or reject"]
```

The guard accepts a candidate only if all four checks pass:

- similarity is at least `0.70`
- vision confidence is at least `0.70`
- subject matches
- category matches

Rejected candidates are stored too, with the reason, so every decision can be audited.

## Run it locally

You need Python 3.11+ and Docker.

```bash
git clone https://github.com/arifxlab/ImageRelevance.git
cd ImageRelevance

python -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt greenlet pytest pytest-asyncio

cp .env.example .env
docker compose up -d
alembic upgrade head
```

`greenlet`, `pytest` and `pytest-asyncio` are listed explicitly because the requirements files do not include them.

**See the pipeline work** using seeded data:

```bash
python scripts/demo.py
```

```text
#1: FOX | similarity=1.0000 | decision=accepted
#2: WOLF | similarity=1.0000 | decision=rejected
#3: OTHER | similarity=0.0000 | decision=rejected

WOLF -> REJECTED | Subject mismatch: expected 'fox', but the image was classified as 'wolf'.
```

**Start the API** (docs at <http://127.0.0.1:8000/docs>) and the worker:

```bash
uvicorn app.main:app --reload
celery -A app.workers.celery_app.celery_app worker --loglevel=INFO   # Windows: add --pool=solo
```

## API

| Method | Route | Purpose |
|---|---|---|
| `POST` `GET` | `/posts`, `/posts/{id}` | Create and read posts |
| `GET` | `/images`, `/images/{id}` | Read images |
| `POST` `GET` | `/posts/{id}/recommendations` | Generate or list ranked suggestions |
| `POST` | `/suggestions/{id}/review` | Approve or reject a suggestion |
| `POST` `GET` | `/jobs`, `/jobs/{id}` | Create a job (idempotent) and check it |
| `GET` | `/health`, `/ready` | Liveness; PostgreSQL and Redis readiness |

## Tests and evaluation

The tests truncate tables, so they use a separate database, `image_relevance_test`, on `localhost:5432`. Create and migrate it once:

```bash
docker compose exec postgres createdb -U postgres image_relevance_test
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/image_relevance_test alembic upgrade head
python -m pytest -q
```

In PowerShell, set `$env:DATABASE_URL` before running Alembic and remove it afterwards.

Last verified December 2026 from a clean checkout in a Linux container: 144 passed, Ruff and mypy clean.

Two scripts check behaviour against small labelled fixtures:

| Script | Result | What it measures |
|---|---|---|
| `python scripts/evaluate.py` | 9/9 correct | Guard decisions, including threshold edge cases |
| `python scripts/evaluate_ranking.py` | Precision@1 of 3/4 | Ranking. One case is wrong on purpose to prove the evaluator catches it, so the script exits with code 1 |

These are regression fixtures. They say nothing about model accuracy on real images.

## Documentation

[Architecture](docs/ARCHITECTURE.md) · [API](docs/API.md) · [Database](docs/DATABASE.md) · [AI pipeline](docs/AI_PIPELINE.md) · [Human review](docs/HUMAN_REVIEW.md) · [Evaluation](docs/EVALUATION.md) · [Failure hardening](docs/FAILURE_HARDENING.md) · [Configuration](docs/CONFIGURATION.md) · [Setup](docs/SETUP.md)

## Next steps

1. Add a concrete vision provider and embedding provider.
2. Call them from the worker, and add an image registration endpoint.
3. Evaluate on real, licensed images.

## License

[MIT](LICENSE)
