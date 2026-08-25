from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.image import Image


async def get_image(
    session: AsyncSession,
    image_id: UUID,
) -> Image | None:
    return await session.get(Image, image_id)


async def list_images(
    session: AsyncSession,
    limit: int = 100,
) -> list[Image]:
    result = await session.execute(
        select(Image)
        .order_by(Image.created_at.asc())
        .limit(limit)
    )

    return list(result.scalars().all())
