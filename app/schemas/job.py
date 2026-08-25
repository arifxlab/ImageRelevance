from uuid import UUID

from pydantic import BaseModel, Field


class CreateJobRequest(BaseModel):
    idempotency_key: str = Field(min_length=1, max_length=255)
    total_items: int = Field(gt=0)


class JobResponse(BaseModel):
    id: UUID
    idempotency_key: str
    status: str
    total_items: int
    processed_items: int
    failed_items: int
    retry_count: int
    error_message: str | None
