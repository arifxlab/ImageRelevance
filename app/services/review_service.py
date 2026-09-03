from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.review import SuggestionStatus
from app.domain.review_state import transition
from app.repositories.review_repository import create_review
from app.repositories.suggestion_repository import get_suggestion


async def review_suggestion(
    session: AsyncSession,
    suggestion_id: UUID,
    decision: SuggestionStatus,
    reason: str | None = None,
):
    suggestion = await get_suggestion(
        session=session,
        suggestion_id=suggestion_id,
    )

    if suggestion is None:
        raise ValueError(
            f"Suggestion not found: {suggestion_id}"
        )

    current_status = SuggestionStatus(suggestion.status)

    new_status = transition(
        current_status,
        decision,
    )

    suggestion.status = new_status.value

    review = await create_review(
        session=session,
        suggestion_id=suggestion.id,
        decision=decision.value,
        reason=reason,
    )

    await session.commit()

    return suggestion, review
