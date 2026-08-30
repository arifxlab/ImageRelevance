from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.suggestion import Suggestion


async def create_suggestion(
    session: AsyncSession,
    post_id: UUID,
    image_id: UUID,
    similarity: float,
    decision: str,
    explanation: str,
    status: str = "pending",
) -> Suggestion:
    suggestion = Suggestion(
        post_id=post_id,
        image_id=image_id,
        similarity=similarity,
        decision=decision,
        explanation=explanation,
        status=status,
    )

    session.add(suggestion)
    await session.flush()

    return suggestion


async def get_suggestion(
    session: AsyncSession,
    suggestion_id: UUID,
) -> Suggestion | None:
    return await session.get(Suggestion, suggestion_id)


async def list_suggestions_for_post(
    session: AsyncSession,
    post_id: UUID,
    limit: int = 100,
) -> list[Suggestion]:
    result = await session.execute(
        select(Suggestion)
        .where(Suggestion.post_id == post_id)
        .order_by(Suggestion.created_at.asc())
        .limit(limit)
    )

    return list(result.scalars().all())
