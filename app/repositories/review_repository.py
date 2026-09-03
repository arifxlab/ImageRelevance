from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.review import Review


async def create_review(
    session: AsyncSession,
    suggestion_id: UUID,
    decision: str,
    reason: str | None = None,
) -> Review:
    review = Review(
        suggestion_id=suggestion_id,
        decision=decision,
        reason=reason,
    )

    session.add(review)
    await session.flush()

    return review


async def get_review(
    session: AsyncSession,
    review_id: UUID,
) -> Review | None:
    return await session.get(Review, review_id)


async def list_reviews_for_suggestion(
    session: AsyncSession,
    suggestion_id: UUID,
    limit: int = 100,
) -> list[Review]:
    result = await session.execute(
        select(Review)
        .where(Review.suggestion_id == suggestion_id)
        .order_by(Review.created_at.asc())
        .limit(limit)
    )

    return list(result.scalars().all())
