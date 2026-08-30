from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.repositories.post_repository import get_post
from app.repositories.suggestion_repository import (
    list_suggestions_for_post,
)
from app.schemas.recommendation import (
    GenerateRecommendationsRequest,
    SuggestionResponse,
)
from app.services.recommendation_service import (
    generate_recommendations,
)

router = APIRouter(
    prefix="/posts",
    tags=["recommendations"],
)


async def get_session():
    async with AsyncSessionLocal() as session:
        yield session


SessionDependency = Annotated[
    AsyncSession,
    Depends(get_session),
]


@router.post(
    "/{post_id}/recommendations",
    response_model=list[SuggestionResponse],
    status_code=status.HTTP_201_CREATED,
)
async def generate_recommendations_endpoint(
    post_id: UUID,
    payload: GenerateRecommendationsRequest,
    session: SessionDependency,
) -> list[SuggestionResponse]:
    post = await get_post(
        session=session,
        post_id=post_id,
    )

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post not found: {post_id}",
        )

    try:
        suggestions = await generate_recommendations(
            session=session,
            post_id=post_id,
            expected_subject=payload.expected_subject,
            expected_category=payload.expected_category,
            model=payload.model,
            limit=payload.limit,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return [
        SuggestionResponse.model_validate(suggestion)
        for suggestion in suggestions
    ]


@router.get(
    "/{post_id}/recommendations",
    response_model=list[SuggestionResponse],
)
async def list_recommendations_endpoint(
    post_id: UUID,
    session: SessionDependency,
) -> list[SuggestionResponse]:
    post = await get_post(
        session=session,
        post_id=post_id,
    )

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post not found: {post_id}",
        )

    suggestions = await list_suggestions_for_post(
        session=session,
        post_id=post_id,
    )

    return [
        SuggestionResponse.model_validate(suggestion)
        for suggestion in suggestions
    ]
