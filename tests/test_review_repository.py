from uuid import uuid4

import pytest

from app.db.session import AsyncSessionLocal
from app.models.image import Image
from app.models.post import Post
from app.models.suggestion import Suggestion
from app.repositories.review_repository import (
    create_review,
    get_review,
    list_reviews_for_suggestion,
)


@pytest.mark.asyncio
async def test_create_review_persists_review():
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
                source_url="https://example.com/review.jpg",
                filename="review.jpg",
                mime_type="image/jpeg",
            )
        )
        await session.flush()

        suggestion = Suggestion(
            post_id=post_id,
            image_id=image_id,
            similarity=0.95,
            decision="accepted",
            explanation="Strong semantic match.",
            status="pending",
        )
        session.add(suggestion)
        await session.flush()

        review = await create_review(
            session=session,
            suggestion_id=suggestion.id,
            decision="approved",
            reason="Human reviewer confirmed the image is relevant.",
        )

        await session.commit()

        assert review.id is not None
        assert review.suggestion_id == suggestion.id
        assert review.decision == "approved"
        assert review.reason == (
            "Human reviewer confirmed the image is relevant."
        )


@pytest.mark.asyncio
async def test_get_review_returns_existing_review():
    post_id = uuid4()
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="Get Review",
                content="Review retrieval test.",
            )
        )
        session.add(
            Image(
                id=image_id,
                source_url="https://example.com/get-review.jpg",
                filename="get-review.jpg",
                mime_type="image/jpeg",
            )
        )
        await session.flush()

        suggestion = Suggestion(
            post_id=post_id,
            image_id=image_id,
            similarity=0.90,
            decision="accepted",
            explanation="Candidate passed.",
            status="pending",
        )
        session.add(suggestion)
        await session.flush()

        review = await create_review(
            session=session,
            suggestion_id=suggestion.id,
            decision="rejected",
            reason="Human reviewer rejected the candidate.",
        )

        await session.commit()
        review_id = review.id

    async with AsyncSessionLocal() as session:
        result = await get_review(session, review_id)

        assert result is not None
        assert result.id == review_id
        assert result.decision == "rejected"


@pytest.mark.asyncio
async def test_get_review_returns_none_for_missing_review():
    async with AsyncSessionLocal() as session:
        result = await get_review(session, uuid4())

        assert result is None


@pytest.mark.asyncio
async def test_list_reviews_for_suggestion_returns_matching_reviews():
    post_id = uuid4()
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="Review List",
                content="Review list test.",
            )
        )
        session.add(
            Image(
                id=image_id,
                source_url="https://example.com/review-list.jpg",
                filename="review-list.jpg",
                mime_type="image/jpeg",
            )
        )
        await session.flush()

        suggestion = Suggestion(
            post_id=post_id,
            image_id=image_id,
            similarity=0.91,
            decision="accepted",
            explanation="Candidate passed.",
            status="pending",
        )
        session.add(suggestion)
        await session.flush()

        first_review = await create_review(
            session=session,
            suggestion_id=suggestion.id,
            decision="rejected",
            reason="First decision.",
        )

        second_review = await create_review(
            session=session,
            suggestion_id=suggestion.id,
            decision="approved",
            reason="Second decision.",
        )

        await session.commit()

        first_review_id = first_review.id
        second_review_id = second_review.id

    async with AsyncSessionLocal() as session:
        results = await list_reviews_for_suggestion(
            session=session,
            suggestion_id=suggestion.id,
        )

        assert len(results) == 2
        assert {review.id for review in results} == {
            first_review_id,
            second_review_id,
        }


@pytest.mark.asyncio
async def test_list_reviews_for_suggestion_respects_limit():
    post_id = uuid4()
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="Review Limit",
                content="Review limit test.",
            )
        )
        session.add(
            Image(
                id=image_id,
                source_url="https://example.com/review-limit.jpg",
                filename="review-limit.jpg",
                mime_type="image/jpeg",
            )
        )
        await session.flush()

        suggestion = Suggestion(
            post_id=post_id,
            image_id=image_id,
            similarity=0.93,
            decision="accepted",
            explanation="Candidate passed.",
            status="pending",
        )
        session.add(suggestion)
        await session.flush()

        for index in range(5):
            await create_review(
                session=session,
                suggestion_id=suggestion.id,
                decision="approved",
                reason=f"Review {index}.",
            )

        await session.commit()
        suggestion_id = suggestion.id

    async with AsyncSessionLocal() as session:
        results = await list_reviews_for_suggestion(
            session=session,
            suggestion_id=suggestion_id,
            limit=2,
        )

        assert len(results) == 2
