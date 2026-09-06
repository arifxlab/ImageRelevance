# API Documentation

## Overview

FlyRank Capstone exposes a FastAPI HTTP API for image discovery, post management,
semantic image recommendations, human review, background processing jobs, and
service health checks.

The API is intentionally small and focused on the current backend capabilities.
The routes documented here are the current implementation source of truth.

## Base URL

For local development:

    http://127.0.0.1:8000

FastAPI also exposes interactive API documentation when the application is running:

    /docs

OpenAPI schema:

    /openapi.json

---

# Health

## GET /health

Returns a lightweight service health response.

### Response

```json
{
  "status": "ok",
  "service": "FlyRank Capstone â€” Image Relevance & Auto-Tagging"
}
```

### Status Codes

- 200 OK

## GET /ready

Readiness check. Checks connectivity to the PostgreSQL database and Redis.

A successful response means both dependencies responded successfully.

### Response

```json
{
  "status": "ready",
  "postgres": "ok",
  "redis": "ok"
}
```

### Status Codes

- 200 OK
- Dependency connection failures propagate as server errors.

---

# Images

## GET /images

Lists stored images.

### Query Parameters

| Parameter | Type    | Default | Constraints |
|-----------|---------|---------|-------------|
| limit     | integer | 100     | 1 to 100    |

### Example

```
GET /images?limit=20
```

### Response

```json
{
  "items": [
    {
      "id": "00000000-0000-0000-0000-000000000000",
      "source_url": "https://example.com/image.jpg",
      "filename": "fox.jpg",
      "mime_type": "image/jpeg",
      "status": "ready"
    }
  ],
  "count": 1
}
```

### Response Fields

| Field              | Type    | Description                          |
|--------------------|---------|---------------------------------------|
| items              | array   | Image records                        |
| count              | integer | Number of returned records           |
| items[].id         | UUID    | Image identifier                     |
| items[].source_url | string  | Source image URL                     |
| items[].filename   | string/null | Original filename when available |
| items[].mime_type  | string  | Image MIME type                      |
| items[].status     | string  | Current image processing status      |

### Status Codes

- 200 OK
- 422 Unprocessable Entity for invalid query parameters

## GET /images/{image_id}

Returns one image by UUID.

### Path Parameters

| Parameter | Type | Description       |
|-----------|------|-------------------|
| image_id  | UUID | Image identifier  |

### Response

Returns an `ImageResponse`.

```json
{
  "id": "00000000-0000-0000-0000-000000000000",
  "source_url": "https://example.com/image.jpg",
  "filename": "fox.jpg",
  "mime_type": "image/jpeg",
  "status": "ready"
}
```

### Status Codes

- 200 OK
- 404 Not Found when the image does not exist
- 422 Unprocessable Entity for an invalid UUID

---

# Posts

## POST /posts

Creates a new post.

### Request Body

```json
{
  "title": "Foxes in the Wild",
  "content": "An article about fox behavior and wildlife."
}
```

### Validation

| Field   | Type   | Constraints                      |
|---------|--------|-----------------------------------|
| title   | string | Required, 1â€“255 characters        |
| content | string | Required, at least 1 character    |

### Response

```json
{
  "id": "00000000-0000-0000-0000-000000000000",
  "title": "Foxes in the Wild",
  "content": "An article about fox behavior and wildlife.",
  "status": "pending"
}
```

### Status Codes

- 201 Created
- 422 Unprocessable Entity for invalid request data
- 500 Internal Server Error for unexpected creation failures

## GET /posts

Lists posts.

### Query Parameters

| Parameter | Type    | Default | Constraints |
|-----------|---------|---------|-------------|
| limit     | integer | 100     | 1 to 100    |

### Response

Returns an array of `PostResponse` objects.

```json
[
  {
    "id": "00000000-0000-0000-0000-000000000000",
    "title": "Foxes in the Wild",
    "content": "An article about fox behavior and wildlife.",
    "status": "pending"
  }
]
```

### Status Codes

- 200 OK
- 422 Unprocessable Entity for invalid query parameters

## GET /posts/{post_id}

Returns one post by UUID.

### Status Codes

- 200 OK
- 404 Not Found when the post does not exist
- 422 Unprocessable Entity for an invalid UUID

---

# Recommendations

## POST /posts/{post_id}/recommendations

Generates image recommendations for a post using semantic similarity and the
mismatch guard.

The recommendation pipeline:

1. Loads the post embedding.
2. Searches image embeddings using pgvector similarity.
3. Loads image metadata.
4. Evaluates each candidate with the mismatch guard.
5. Creates a suggestion record.
6. Returns the generated suggestions.

### Path Parameters

| Parameter | Type | Description  |
|-----------|------|--------------|
| post_id   | UUID | Target post  |

### Request Body

```json
{
  "expected_subject": "fox",
  "expected_category": "wildlife",
  "model": "embedding-model",
  "limit": 10
}
```

### Validation

| Field              | Type    | Constraints              |
|--------------------|---------|----------------------------|
| expected_subject   | string  | Required, 1â€“255 characters |
| expected_category  | string  | Required, 1â€“100 characters |
| model              | string  | Required, 1â€“255 characters |
| limit              | integer | Default 10, range 1â€“100    |

### Response

Returns an array of `SuggestionResponse` objects.

```json
[
  {
    "id": "00000000-0000-0000-0000-000000000000",
    "post_id": "00000000-0000-0000-0000-000000000000",
    "image_id": "00000000-0000-0000-0000-000000000000",
    "similarity": 0.92,
    "decision": "accepted",
    "explanation": "Image passed similarity, subject, category, and confidence checks.",
    "status": "pending"
  }
]
```

### Mismatch Guard

The current mismatch guard requires:

- Similarity >= 0.70
- Vision confidence >= 0.70
- Subject matches the expected subject
- Category matches the expected category

Subject and category comparisons are whitespace-trimmed and case-insensitive.

Candidates failing a guard check are persisted with a `rejected` decision and an
explanation describing the failed check.

### Status Codes

- 201 Created
- 404 Not Found when the post does not exist
- 422 Unprocessable Entity for invalid request data or a missing post embedding

## GET /posts/{post_id}/recommendations

Lists previously generated suggestions for a post.

### Path Parameters

| Parameter | Type | Description  |
|-----------|------|--------------|
| post_id   | UUID | Target post  |

### Response

Returns an array of `SuggestionResponse` objects.

### Status Codes

- 200 OK
- 404 Not Found when the post does not exist
- 422 Unprocessable Entity for an invalid UUID

---

# Human Review

## POST /suggestions/{suggestion_id}/review

Records a human decision about a generated suggestion.

### Path Parameters

| Parameter      | Type | Description               |
|----------------|------|----------------------------|
| suggestion_id  | UUID | Suggestion being reviewed  |

### Request Body

```json
{
  "decision": "approved",
  "reason": "Image matches the article subject and category."
}
```

### Request Fields

| Field    | Type   | Constraints                          |
|----------|--------|----------------------------------------|
| decision | enum   | `approved` or `rejected`               |
| reason   | string/null | Optional, maximum 2000 characters |

### Review State Machine

```
pending
   â”œâ”€â”€ approved
   â””â”€â”€ rejected
```

`approved` and `rejected` are terminal states.

A second review of an already finalized suggestion is rejected by the state
transition rules.

### Response

```json
{
  "suggestion_id": "00000000-0000-0000-0000-000000000000",
  "status": "approved",
  "review_id": "00000000-0000-0000-0000-000000000000",
  "decision": "approved",
  "reason": "Image matches the article subject and category."
}
```

### Status Codes

- 200 OK
- 404 Not Found when the suggestion does not exist
- 409 Conflict for an invalid suggestion state transition
- 422 Unprocessable Entity for invalid request data or other validation failures

Every successful review creates an audit record containing the suggestion,
decision, optional reason, and timestamp.

---

# Processing Jobs

## POST /jobs

Creates or retrieves a background processing job using an idempotency key.

If the same idempotency key is submitted again, the existing job is returned
instead of creating a duplicate job.

### Request Body

```json
{
  "idempotency_key": "image-batch-2026-001",
  "total_items": 50
}
```

### Validation

| Field            | Type    | Constraints                    |
|------------------|---------|----------------------------------|
| idempotency_key  | string  | Required, 1â€“255 characters      |
| total_items      | integer | Required, greater than 0        |

### Response

```json
{
  "id": "00000000-0000-0000-0000-000000000000",
  "idempotency_key": "image-batch-2026-001",
  "status": "queued",
  "total_items": 50,
  "processed_items": 0,
  "failed_items": 0,
  "retry_count": 0,
  "error_message": null
}
```

### Idempotency Behavior

The idempotency key is protected by a database uniqueness constraint.

The service also handles concurrent creation races by catching a uniqueness
violation, rolling back, and retrieving the existing job.

### Dispatch Failure

If a newly created job cannot be dispatched to the background worker, the job
is marked as failed and the API returns a generic 500 Internal Server Error
response rather than exposing internal exception details.

### Status Codes

- 201 Created
- 422 Unprocessable Entity for invalid request data
- 500 Internal Server Error for unexpected creation or dispatch failures

## GET /jobs/{job_id}

Returns a processing job by UUID.

### Path Parameters

| Parameter | Type | Description                  |
|-----------|------|-------------------------------|
| job_id    | UUID | Processing job identifier    |

### Response

Returns a `JobResponse`.

### Status Codes

- 200 OK
- 404 Not Found when the job does not exist
- 422 Unprocessable Entity for an invalid UUID

---

# Common Validation Behavior

FastAPI and Pydantic validate request parameters before entering the endpoint
logic.

Common validation failures return:

```json
{
  "detail": [
    {
      "loc": ["body", "field"],
      "msg": "..."
    }
  ]
}
```

Examples of rejected input include:

- Empty required strings
- Strings exceeding documented maximum lengths
- `limit` values below 1 or above 100
- Non-positive `total_items`
- Invalid UUID path parameters
- Unsupported review decisions
- Confidence values outside 0.0 to 1.0

---

# Error Handling Principles

The API follows several hardening principles:

- Do not expose raw internal exceptions to API clients.
- Use 404 when a required resource does not exist.
- Use 409 for invalid review state transitions.
- Use 422 for invalid request data and domain validation failures.
- Roll back database transactions when persistence operations fail.
- Use generic error messages for unexpected internal failures.
- Log unexpected server-side failures for diagnostics.

---

# AI Pipeline Summary

The API is part of a larger image relevance pipeline:

```
Image
  |
  v
Vision Analysis
  |
  v
Structured Metadata
  |
  v
Image Embedding
  |
  v
Post Embedding
  |
  v
Vector Similarity Search
  |
  v
Mismatch Guard
  |
  +---- rejected ----> Suggestion
  |
  +---- accepted ----> Suggestion
                           |
                           v
                      Human Review
                           |
                    +------+------+
                    |             |
                 Approved       Rejected
```

The mismatch guard is deliberately placed after semantic retrieval so that
high-similarity but semantically incorrect candidates can still be rejected.

---

# Evaluation

The API and domain behavior are supported by deterministic evaluation fixtures.

**Mismatch Guard**

- Dataset size: 9 cases
- Accuracy: 100% (9/9)
- False positives: 0
- False negatives: 0
- Boundary threshold cases included

**Ranking**

- Dataset size: 4 labeled ranking queries
- Precision@1: 75% (3/4)
- One intentionally negative case verifies that the evaluator detects an
  incorrect top-ranked result.

These metrics validate deterministic system behavior and regression detection.
They are not claims of production-scale model accuracy.

Evaluation commands:

```
python scripts/evaluate.py
python scripts/evaluate_ranking.py
python -m pytest tests/test_evaluation.py -q
```

---

# Development Verification

Run the complete regression suite:

```
python -m pytest -q
```

Run Ruff:

```
python -m ruff check .
```

Run Ruff formatting verification:

```
python -m ruff format --check .
```

Run mypy:

```
python -m mypy app
```

The Sprint 12 hardening baseline completed with:

- 144 tests passed
- Ruff clean
- Ruff formatting clean
- mypy clean on the hardened service/worker files

---

# Interactive Documentation

When running locally, FastAPI provides interactive OpenAPI documentation at:

```
http://127.0.0.1:8000/docs
```

This interface should be treated as the most convenient interactive reference
for trying the currently registered routes.

The generated OpenAPI schema is available at:

```
http://127.0.0.1:8000/openapi.json
```

---

# API Design Principles

The API follows these project principles:

- Validate inputs at the API boundary.
- Keep database transactions explicit.
- Prevent duplicate processing through idempotency.
- Separate semantic retrieval from safety validation.
- Keep human review auditable.
- Avoid leaking internal failures.
- Keep slow processing in background workers.
- Make evaluation deterministic and reproducible.
- Keep API documentation synchronized with the implementation.
- Prefer explainable rejection reasons over silent filtering.
