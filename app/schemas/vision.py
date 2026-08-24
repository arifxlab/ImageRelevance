from pydantic import BaseModel, Field


class VisionAnalysis(BaseModel):
    subject: str = Field(min_length=1, max_length=255)
    category: str = Field(min_length=1, max_length=100)
    attributes: list[str] = Field(default_factory=list)
    caption: str = Field(min_length=1)
    confidence: float = Field(ge=0.0, le=1.0)
    tags: list[str] = Field(default_factory=list)
