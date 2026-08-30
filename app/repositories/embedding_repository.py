from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.embedding import Embedding


async def create_image_embedding(
    session: AsyncSession,
    image_id: UUID,
    model: str,
    vector: list[float],
) -> Embedding:
    embedding = Embedding(
        image_id=image_id,
        model=model,
        dimensions=len(vector),
        vector=vector,
    )

    session.add(embedding)
    await session.flush()

    return embedding


async def create_post_embedding(
    session: AsyncSession,
    post_id: UUID,
    model: str,
    vector: list[float],
) -> Embedding:
    embedding = Embedding(
        post_id=post_id,
        model=model,
        dimensions=len(vector),
        vector=vector,
    )

    session.add(embedding)
    await session.flush()

    return embedding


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


async def search_similar_images(
    session: AsyncSession,
    query_vector: list[float],
    model: str | None = None,
    limit: int = 10,
) -> list[Embedding]:
    distance = Embedding.vector.cosine_distance(query_vector)

    statement = (
        select(Embedding)
        .where(Embedding.image_id.is_not(None))
        .order_by(distance.asc())
        .limit(limit)
    )

    if model is not None:
        statement = statement.where(
            Embedding.model == model
        )

    result = await session.execute(statement)

    return list(result.scalars().all())


async def search_similar_images_with_scores(
    session: AsyncSession,
    query_vector: list[float],
    model: str | None = None,
    limit: int = 10,
) -> list[tuple[Embedding, float]]:
    distance = Embedding.vector.cosine_distance(query_vector)

    statement = (
        select(
            Embedding,
            distance.label("distance"),
        )
        .where(Embedding.image_id.is_not(None))
        .order_by(distance.asc())
        .limit(limit)
    )

    if model is not None:
        statement = statement.where(
            Embedding.model == model
        )

    result = await session.execute(statement)

    candidates: list[tuple[Embedding, float]] = []

    for embedding, cosine_distance in result.all():
        similarity = 1.0 - float(cosine_distance)
        candidates.append((embedding, similarity))

    return candidates
