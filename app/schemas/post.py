from uuid import UUID

from pydantic import BaseModel, Field


class CreatePostRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)


class PostResponse(BaseModel):
    id: UUID
    title: str
    content: str
    status: str
