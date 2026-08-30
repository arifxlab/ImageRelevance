from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.post import Post


async def create_post(
    session: AsyncSession,
    title: str,
    content: str,
) -> Post:
    post = Post(
        title=title,
        content=content,
    )

    session.add(post)
    await session.flush()

    return post


async def get_post(
    session: AsyncSession,
    post_id: UUID,
) -> Post | None:
    return await session.get(Post, post_id)


async def list_posts(
    session: AsyncSession,
    limit: int = 100,
) -> list[Post]:
    result = await session.execute(
        select(Post)
        .order_by(Post.created_at.asc())
        .limit(limit)
    )

    return list(result.scalars().all())
