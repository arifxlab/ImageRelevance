from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.review import SuggestionStatus


class ReviewSuggestionRequest(BaseModel):
    decision: SuggestionStatus
    reason: str | None = Field(
        default=None,
        max_length=2000,
    )


class ReviewSuggestionResponse(BaseModel):
    suggestion_id: UUID
    status: SuggestionStatus
    review_id: UUID
    decision: SuggestionStatus
    reason: str | None
