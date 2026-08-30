from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class GenerateRecommendationsRequest(BaseModel):
    expected_subject: str = Field(min_length=1, max_length=255)
    expected_category: str = Field(min_length=1, max_length=100)
    model: str = Field(min_length=1, max_length=255)
    limit: int = Field(default=10, ge=1, le=100)


class SuggestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    post_id: UUID
    image_id: UUID
    similarity: float
    decision: str
    explanation: str
    status: str
