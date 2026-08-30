import pytest
from uuid import uuid4

from app.db.session import AsyncSessionLocal
from app.models.image import Image
from app.models.post import Post
from app.models.suggestion import Suggestion
from app.repositories.suggestion_repository import (
    create_suggestion,
    get_suggestion,
    list_suggestions_for_post,
)


@pytest.mark.asyncio
async def test_create_suggestion_persists_suggestion():
    post_id = uuid4()
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="Fox Wildlife Post",
                content="A post about a fox in the forest.",
            )
        )
        session.add(
            Image(
                id=image_id,
                source_url="https://example.com/fox.jpg",
                filename="fox.jpg",
                mime_type="image/jpeg",
            )
        )
        await session.flush()

        suggestion = await create_suggestion(
            session=session,
            post_id=post_id,
            image_id=image_id,
            similarity=0.92,
            decision="accepted",
            explanation="Image passed all relevance checks.",
        )

        await session.commit()

        assert suggestion.id is not None
        assert suggestion.post_id == post_id
        assert suggestion.image_id == image_id
        assert suggestion.similarity == 0.92
        assert suggestion.decision == "accepted"
        assert suggestion.explanation == "Image passed all relevance checks."
        assert suggestion.status == "pending"


@pytest.mark.asyncio
async def test_get_suggestion_returns_existing_suggestion():
    post_id = uuid4()
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="Fox Post",
                content="A fox in a forest.",
            )
        )
        session.add(
            Image(
                id=image_id,
                source_url="https://example.com/fox-get.jpg",
                filename="fox-get.jpg",
                mime_type="image/jpeg",
            )
        )
        await session.flush()

        suggestion = await create_suggestion(
            session=session,
            post_id=post_id,
            image_id=image_id,
            similarity=0.88,
            decision="accepted",
            explanation="Strong semantic match.",
        )

        await session.commit()
        suggestion_id = suggestion.id

    async with AsyncSessionLocal() as session:
        result = await get_suggestion(session, suggestion_id)

        assert result is not None
        assert result.id == suggestion_id
        assert result.post_id == post_id
        assert result.image_id == image_id


@pytest.mark.asyncio
async def test_get_suggestion_returns_none_for_missing_suggestion():
    async with AsyncSessionLocal() as session:
        result = await get_suggestion(session, uuid4())

        assert result is None


@pytest.mark.asyncio
async def test_list_suggestions_for_post_returns_only_matching_post():
    first_post_id = uuid4()
    second_post_id = uuid4()
    first_image_id = uuid4()
    second_image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add_all(
            [
                Post(
                    id=first_post_id,
                    title="First Post",
                    content="First post content.",
                ),
                Post(
                    id=second_post_id,
                    title="Second Post",
                    content="Second post content.",
                ),
                Image(
                    id=first_image_id,
                    source_url="https://example.com/first.jpg",
                    filename="first.jpg",
                    mime_type="image/jpeg",
                ),
                Image(
                    id=second_image_id,
                    source_url="https://example.com/second.jpg",
                    filename="second.jpg",
                    mime_type="image/jpeg",
                ),
            ]
        )
        await session.flush()

        first_suggestion = await create_suggestion(
            session=session,
            post_id=first_post_id,
            image_id=first_image_id,
            similarity=0.91,
            decision="accepted",
            explanation="First match.",
        )

        await create_suggestion(
            session=session,
            post_id=second_post_id,
            image_id=second_image_id,
            similarity=0.95,
            decision="accepted",
            explanation="Second match.",
        )

        await session.commit()

        first_suggestion_id = first_suggestion.id

    async with AsyncSessionLocal() as session:
        results = await list_suggestions_for_post(
            session,
            first_post_id,
        )

        assert len(results) == 1
        assert results[0].id == first_suggestion_id
        assert results[0].post_id == first_post_id


@pytest.mark.asyncio
async def test_list_suggestions_for_post_respects_limit():
    post_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="Limit Test",
                content="Testing suggestion limits.",
            )
        )
        await session.flush()

        for index in range(5):
            image_id = uuid4()

            session.add(
                Image(
                    id=image_id,
                    source_url=f"https://example.com/{index}.jpg",
                    filename=f"{index}.jpg",
                    mime_type="image/jpeg",
                )
            )
            await session.flush()

            await create_suggestion(
                session=session,
                post_id=post_id,
                image_id=image_id,
                similarity=0.80 + (index * 0.01),
                decision="accepted",
                explanation=f"Match {index}.",
            )

        await session.commit()

    async with AsyncSessionLocal() as session:
        results = await list_suggestions_for_post(
            session,
            post_id,
            limit=2,
        )

        assert len(results) == 2
