from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.embedding import Embedding


async def get_embedding_for_image(
    session: AsyncSession,
    image_id: UUID,
) -> Embedding | None:
    result = await session.execute(
        select(Embedding).where(
            Embedding.image_id == image_id
        )
    )

    return result.scalar_one_or_none()


async def get_embedding_for_post(
    session: AsyncSession,
    post_id: UUID,
) -> Embedding | None:
    result = await session.execute(
        select(Embedding).where(
            Embedding.post_id == post_id
        )
    )

    return result.scalar_one_or_none()


async def list_image_embeddings(
    session: AsyncSession,
    model: str | None = None,
    limit: int = 100,
) -> list[Embedding]:
    statement = (
        select(Embedding)
        .where(Embedding.image_id.is_not(None))
        .order_by(Embedding.created_at.asc())
        .limit(limit)
    )

    if model is not None:
        statement = statement.where(
            Embedding.model == model
        )

    result = await session.execute(statement)

    return list(result.scalars().all())
