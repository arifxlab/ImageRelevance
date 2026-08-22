
## 14. API Design

### Images

POST /api/v1/images
- Register an image for processing.

GET /api/v1/images/{image_id}
- Return image details and structured metadata.

POST /api/v1/images/process
- Queue image classification/embedding processing.

### Posts

POST /api/v1/posts
- Create an article/post.

GET /api/v1/posts/{post_id}
- Return post details.

POST /api/v1/posts/{post_id}/embed
- Queue post embedding generation.

### Recommendations

GET /api/v1/posts/{post_id}/images
- Return ranked image suggestions after semantic matching and mismatch-guard evaluation.

POST /api/v1/posts/{post_id}/images/match
- Execute matching for a post and return guarded recommendations.

### Reviews

GET /api/v1/suggestions/{suggestion_id}
- Inspect a suggestion and its guard decision.

POST /api/v1/suggestions/{suggestion_id}/approve
- Approve a suggestion.

POST /api/v1/suggestions/{suggestion_id}/reject
- Reject a suggestion with an optional reason.

### Jobs

GET /api/v1/jobs/{job_id}
- Return background-job status and progress.

### Health

GET /health
- Application health check.

GET /ready
- Readiness check for required infrastructure dependencies.

### API Rules

- All request bodies are validated with Pydantic.
- Invalid input returns a controlled 4xx response.
- API routes do not call AI providers directly.
- API routes do not contain database queries.
- Slow AI processing is queued as background work.
- Recommendation responses include the similarity score, guard decision, and explanation.
- A rejected candidate is never returned as a confident recommendation.

```text
                         ┌─────────────────────┐
                         │      FastAPI        │
                         │      REST API       │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │ Application Services│
                         └──────────┬──────────┘
                                    │
                    ┌───────────────┼────────────────┐
                    │               │                │
                    ▼               ▼                ▼
              Vision Service   Matching Service   Review Service
                    │               │
                    ▼               ▼
              VisionProvider   Mismatch Guard
                    │               │
                    ▼               ▼
               Gemini/Ollama   Similarity + Rules
                    │               │
                    ▼               │
             Image Metadata         │
                    │               │
                    ▼               ▼
              Embeddings ───────► Ranking
                    │
                    ▼
              PostgreSQL
               + pgvector
                    ▲
                    │
          ┌─────────┴─────────┐
          │                   │
       Redis               Celery
          │                   │
          └──────────► Background Jobs
                              │
                     ┌────────┴────────┐
                     ▼                 ▼
                  Vision           Embedding
                  Calls              Calls
                     │                 │
                     └────────┬────────┘
                              ▼
                       AI Cost Records