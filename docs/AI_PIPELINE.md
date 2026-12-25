# AI Pipeline Documentation

## Overview

FlyRank Capstone uses a staged AI pipeline to understand images, represent images and posts as vectors, generate semantic matches, and prevent unsafe or low-confidence recommendations.

The system deliberately separates AI generation from validation and decision-making. AI output is treated as an input that must pass application-level validation and safety checks.

> **Current status:** this page describes the intended end-to-end design. Validation, vector search, the mismatch guard, suggestions and human review are implemented. The vision and embedding providers exist as interfaces only, and the background worker does not call a model yet.

## Pipeline

The high-level flow is:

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
    PostgreSQL + pgvector
      |
      +----------------------+
      |                      |
      v                      v
    Post Embedding      Similarity Search
                             |
                             v
                       Candidate Images
                             |
                             v
                       Mismatch Guard
                             |
                    +--------+--------+
                    |                 |
                 accepted          rejected
                    |                 |
                    v                 v
               Suggestion         Explanation
                    |
                    v
              Human Review
                    |
              +-----+-----+
              |           |
           approved     rejected
              |           |
              v           v
            Final       Final

## Vision Analysis

The vision layer converts an image into structured metadata rather than relying on unstructured model text.

The `VisionAnalysis` schema contains:

- `subject`
- `category`
- `attributes`
- `caption`
- `confidence`
- `tags`

Pydantic validates the structured response before the rest of the application uses it.

Validation includes:

- Required subject
- Required category
- Required caption
- Confidence between `0.0` and `1.0`
- Attribute list
- Tag list
- Maximum field lengths where defined

This creates an explicit boundary between external AI output and internal application logic.

## Vision Provider Abstraction

Vision processing is isolated behind a provider abstraction.

The application can therefore separate:

- Provider-specific API calls
- Model selection
- Prompting
- Response parsing
- Structured validation
- Application-level decision logic

The core recommendation pipeline should not depend directly on one vendor's response format.

## AI Usage Controls

AI workloads are subject to configuration-based limits.

Relevant settings include:

    AI_MAX_CALLS_PER_JOB=100
    AI_MAX_ESTIMATED_COST=0

These settings provide a control boundary for background processing and help prevent uncontrolled AI usage.

API keys and provider credentials are loaded through environment configuration and must not be hardcoded into application source code.

## Embedding Pipeline

Embeddings provide the semantic representation used for image-to-post matching.

The embedding layer is provider-agnostic and stores vector representations in PostgreSQL using pgvector.

The general flow is:

    Source content
        |
        v
    Embedding provider
        |
        v
    Vector representation
        |
        v
    PostgreSQL + pgvector

Image embeddings are associated with image records. Post embeddings are associated with post records.

## Semantic Matching

When recommendations are generated for a post:

1. The post embedding is retrieved.
2. Similar image embeddings are searched.
3. Candidates are ranked by vector similarity.
4. Image metadata is loaded for candidate validation.
5. The mismatch guard evaluates each candidate.
6. Accepted and rejected decisions are persisted as suggestions.

The recommendation service therefore combines semantic retrieval with deterministic safety checks.

## Mismatch Guard

The mismatch guard is a deterministic application-level safety layer.

Current thresholds are:

    MIN_SIMILARITY = 0.70
    MIN_CONFIDENCE = 0.70

A candidate is rejected when:

- Similarity is below the minimum threshold.
- Vision confidence is below the minimum threshold.
- The detected subject does not match the expected subject.
- The detected category does not match the expected category.

Subject and category comparisons are normalized using trimming and case-insensitive comparison.

The guard returns both:

- `accepted` — whether the candidate passed.
- `reason` — a human-readable explanation.

This makes rejection behavior deterministic and auditable.

## Recommendation Generation

The recommendation service performs the following sequence:

1. Load the post embedding.
2. Fail clearly if the embedding does not exist.
3. Search similar image embeddings.
4. Skip candidates without an image ID.
5. Load image metadata.
6. Skip candidates without metadata.
7. Reconstruct validated vision attributes.
8. Evaluate the candidate through the mismatch guard.
9. Create a suggestion containing the decision and explanation.
10. Commit the complete recommendation batch.
11. Roll back the transaction if processing fails.

The transaction boundary prevents partially persisted recommendation batches when an unexpected database or application error occurs.

## Suggestion Decisions

Each recommendation stores:

- Post ID
- Image ID
- Similarity score
- Decision
- Explanation
- Review status
- Creation timestamp

The initial recommendation decision is:

    accepted
    rejected

The review state is tracked separately so automated matching and human approval remain distinct concerns.

## Human Review Integration

Accepted or rejected suggestions can enter the human review workflow.

Review state transitions are controlled by domain logic:

    pending -> approved
    pending -> rejected

Approved and rejected states are terminal.

Every review creates an audit record containing:

- Suggestion ID
- Decision
- Optional reason
- Creation timestamp

This preserves a traceable record of human decisions.

## Failure Handling

The pipeline is designed to fail safely.

Examples include:

- Missing post embedding → explicit validation error
- Missing image metadata → candidate skipped
- Invalid AI output → rejected at schema boundary
- Low similarity → candidate rejected
- Low confidence → candidate rejected
- Subject mismatch → candidate rejected
- Category mismatch → candidate rejected
- Database failure → transaction rollback
- Worker failure → retry or safe terminal failure

The system should never silently convert a failed AI or database operation into a successful recommendation.

## Background Processing

Slow image-processing workloads are designed to run through Celery with Redis as the broker and result infrastructure.

Processing jobs track:

- Status
- Total items
- Processed items
- Failed items
- Retry count
- Error message
- Idempotency key

The worker uses bounded retries and records a safe public failure message after retry exhaustion.

## Evaluation

The AI pipeline includes deterministic evaluation fixtures.

### Mismatch Guard

- Dataset size: 9 cases
- Accuracy: 100% (9/9)
- False positives: 0
- False negatives: 0

The dataset includes valid cases, subject mismatches, category mismatches, low similarity, low confidence, and boundary threshold cases.

### Ranking

- Dataset size: 4 cases
- Precision@1: 75% (3/4)

One intentionally negative ranking case confirms that the evaluator can detect an incorrect top-ranked result.

These fixtures validate deterministic system behavior. They are not production-scale claims about the underlying AI model's accuracy.

## AI Safety Principles

The pipeline follows several core principles:

1. Never blindly trust AI output.
2. Validate structured AI responses at the application boundary.
3. Keep provider-specific logic behind abstractions.
4. Separate semantic retrieval from deterministic safety checks.
5. Record explanations for recommendation decisions.
6. Bound AI usage and estimated cost.
7. Fail safely when dependencies or processing steps fail.
8. Preserve human oversight through review and audit records.
9. Measure system behavior with repeatable evaluation datasets.

## Verification

Run the complete regression suite:

    python -m pytest -q

Run the mismatch guard evaluation:

    python scripts/evaluate.py

Run the ranking evaluation:

    python scripts/evaluate_ranking.py

Run focused evaluation tests:

    python -m pytest tests/test_evaluation.py -q

Run static quality checks:

    ruff check app tests scripts
    ruff format --check app tests scripts
    python -m mypy app

## Current Status

The AI pipeline architecture, semantic matching flow, mismatch guard, human review integration, deterministic evaluation, and hardening controls are implemented and covered by the project's automated tests.

The project currently uses small deterministic evaluation fixtures; expanding the evaluation corpus is a future quality improvement rather than a prerequisite for the current capstone implementation.
