import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.repositories.post_repository import create_post, get_post, list_posts
from app.schemas.post import CreatePostRequest, PostResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/posts", tags=["posts"])


async def get_session():
    async with AsyncSessionLocal() as session:
        yield session


SessionDependency = Annotated[AsyncSession, Depends(get_session)]


def to_post_response(post) -> PostResponse:
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        status=post.status,
    )


@router.post(
    "",
    response_model=PostResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_post_endpoint(
    payload: CreatePostRequest,
    session: SessionDependency,
) -> PostResponse:
    try:
        post = await create_post(
            session=session,
            title=payload.title,
            content=payload.content,
        )

        await session.commit()
        await session.refresh(post)

    except Exception:
        await session.rollback()
        logger.exception("Failed to create post")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error.",
        ) from None

    return to_post_response(post)


@router.get(
    "",
    response_model=list[PostResponse],
)
async def list_post_endpoint(
    session: SessionDependency,
    limit: int = Query(default=100, ge=1, le=100),
) -> list[PostResponse]:
    posts = await list_posts(
        session=session,
        limit=limit,
    )

    return [to_post_response(post) for post in posts]


@router.get(
    "/{post_id}",
    response_model=PostResponse,
)
async def get_post_endpoint(
    post_id: UUID,
    session: SessionDependency,
) -> PostResponse:
    post = await get_post(
        session=session,
        post_id=post_id,
    )

    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post not found: {post_id}",
        )

    return to_post_response(post)
