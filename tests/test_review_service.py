from uuid import uuid4

import pytest

from app.db.session import AsyncSessionLocal
from app.domain.review import SuggestionStatus
from app.models.image import Image
from app.models.post import Post
from app.models.suggestion import Suggestion
from app.services.review_service import review_suggestion


async def create_test_suggestion(
    session,
    status: str = "pending",
):
    post_id = uuid4()
    image_id = uuid4()

    session.add(
        Post(
            id=post_id,
            title="Review Service Test",
            content="Testing human review.",
        )
    )

    session.add(
        Image(
            id=image_id,
            source_url="https://example.com/review-service.jpg",
            filename="review-service.jpg",
            mime_type="image/jpeg",
        )
    )

    await session.flush()

    suggestion = Suggestion(
        post_id=post_id,
        image_id=image_id,
        similarity=0.95,
        decision="accepted",
        explanation="Strong match.",
        status=status,
    )

    session.add(suggestion)
    await session.flush()

    return suggestion


@pytest.mark.asyncio
async def test_review_suggestion_approves_pending_suggestion():
    async with AsyncSessionLocal() as session:
        suggestion = await create_test_suggestion(session)

        suggestion_id = suggestion.id

        updated_suggestion, review = await review_suggestion(
            session=session,
            suggestion_id=suggestion_id,
            decision=SuggestionStatus.APPROVED,
            reason="Human reviewer confirmed relevance.",
        )

        assert updated_suggestion.status == "approved"
        assert review.suggestion_id == suggestion_id
        assert review.decision == "approved"
        assert review.reason == (
            "Human reviewer confirmed relevance."
        )


@pytest.mark.asyncio
async def test_review_suggestion_rejects_pending_suggestion():
    async with AsyncSessionLocal() as session:
        suggestion = await create_test_suggestion(session)

        updated_suggestion, review = await review_suggestion(
            session=session,
            suggestion_id=suggestion.id,
            decision=SuggestionStatus.REJECTED,
            reason="Human reviewer found the image unsuitable.",
        )

        assert updated_suggestion.status == "rejected"
        assert review.decision == "rejected"
        assert review.reason == (
            "Human reviewer found the image unsuitable."
        )


@pytest.mark.asyncio
async def test_review_suggestion_rejects_approved_suggestion():
    async with AsyncSessionLocal() as session:
        suggestion = await create_test_suggestion(
            session,
            status="approved",
        )

        with pytest.raises(
            ValueError,
            match="Invalid suggestion state transition",
        ):
            await review_suggestion(
                session=session,
                suggestion_id=suggestion.id,
                decision=SuggestionStatus.REJECTED,
                reason="Invalid second decision.",
            )


@pytest.mark.asyncio
async def test_review_suggestion_rejects_rejected_suggestion():
    async with AsyncSessionLocal() as session:
        suggestion = await create_test_suggestion(
            session,
            status="rejected",
        )

        with pytest.raises(
            ValueError,
            match="Invalid suggestion state transition",
        ):
            await review_suggestion(
                session=session,
                suggestion_id=suggestion.id,
                decision=SuggestionStatus.APPROVED,
                reason="Invalid second decision.",
            )


@pytest.mark.asyncio
async def test_review_suggestion_requires_existing_suggestion():
    async with AsyncSessionLocal() as session:
        with pytest.raises(
            ValueError,
            match="Suggestion not found",
        ):
            await review_suggestion(
                session=session,
                suggestion_id=uuid4(),
                decision=SuggestionStatus.APPROVED,
            )



@pytest.mark.asyncio
async def test_review_suggestion_rolls_back_status_change_when_review_creation_fails():
    async with AsyncSessionLocal() as session:
        suggestion = await create_test_suggestion(session)
        suggestion_id = suggestion.id
        await session.commit()

    async with AsyncSessionLocal() as session:
        with pytest.MonkeyPatch.context() as monkeypatch:
            async def failing_create_review(*args, **kwargs):
                raise RuntimeError("review persistence failed")

            monkeypatch.setattr(
                "app.services.review_service.create_review",
                failing_create_review,
            )

            with pytest.raises(
                RuntimeError,
                match="review persistence failed",
            ):
                await review_suggestion(
                    session=session,
                    suggestion_id=suggestion_id,
                    decision=SuggestionStatus.APPROVED,
                    reason="This should roll back.",
                )

            await session.rollback()

        persisted = await session.get(
            Suggestion,
            suggestion_id,
        )

        assert persisted is not None
        assert persisted.status == "pending"
