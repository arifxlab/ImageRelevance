from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.schemas.review import (
    ReviewSuggestionRequest,
    ReviewSuggestionResponse,
)
from app.services.review_service import review_suggestion

router = APIRouter(
    prefix="/suggestions",
    tags=["reviews"],
)


async def get_session():
    async with AsyncSessionLocal() as session:
        yield session


SessionDependency = Annotated[
    AsyncSession,
    Depends(get_session),
]


@router.post(
    "/{suggestion_id}/review",
    response_model=ReviewSuggestionResponse,
    status_code=status.HTTP_200_OK,
)
async def review_suggestion_endpoint(
    suggestion_id: UUID,
    payload: ReviewSuggestionRequest,
    session: SessionDependency,
) -> ReviewSuggestionResponse:
    try:
        suggestion, review = await review_suggestion(
            session=session,
            suggestion_id=suggestion_id,
            decision=payload.decision,
            reason=payload.reason,
        )
    except ValueError as exc:
        message = str(exc)

        if message.startswith("Suggestion not found"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message,
            ) from exc

        if message.startswith(
            "Invalid suggestion state transition"
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=message,
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=message,
        ) from exc

    return ReviewSuggestionResponse(
        suggestion_id=suggestion.id,
        status=suggestion.status,
        review_id=review.id,
        decision=review.decision,
        reason=review.reason,
    )
