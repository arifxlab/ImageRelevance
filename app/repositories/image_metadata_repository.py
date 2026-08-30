from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.image_metadata import ImageMetadata


async def get_image_metadata(
    session: AsyncSession,
    image_id: UUID,
) -> ImageMetadata | None:
    result = await session.execute(
        select(ImageMetadata).where(
            ImageMetadata.image_id == image_id
        )
    )

    return result.scalar_one_or_none()
