from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source_url: str
    filename: str | None
    mime_type: str
    status: str


class ImageListResponse(BaseModel):
    items: list[ImageResponse]
    count: int
