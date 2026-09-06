from uuid import uuid4

import pytest

from app.db.session import AsyncSessionLocal
from app.models.embedding import Embedding
from app.models.image import Image
from app.models.image_metadata import ImageMetadata
from app.models.post import Post
from app.services.recommendation_service import (
    generate_recommendations,
)


@pytest.mark.asyncio
async def test_generate_recommendations_accepts_matching_image():
    post_id = uuid4()
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="Fox photography",
                content="A fox in a forest.",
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

        session.add_all(
            [
                Embedding(
                    post_id=post_id,
                    model="recommendation-test",
                    dimensions=3,
                    vector=[1.0, 0.0, 0.0],
                ),
                Embedding(
                    image_id=image_id,
                    model="recommendation-test",
                    dimensions=3,
                    vector=[1.0, 0.0, 0.0],
                ),
                ImageMetadata(
                    image_id=image_id,
                    subject="fox",
                    category="animal",
                    attributes="fur, wild",
                    caption="A fox in a forest.",
                    confidence=0.95,
                ),
            ]
        )

        await session.commit()

        results = await generate_recommendations(
            session,
            post_id=post_id,
            expected_subject="fox",
            expected_category="animal",
            model="recommendation-test",
            limit=10,
        )

        assert len(results) == 1
        assert results[0].image_id == image_id
        assert results[0].decision == "accepted"
        assert results[0].similarity == pytest.approx(1.0)


@pytest.mark.asyncio
async def test_generate_recommendations_rejects_subject_mismatch():
    post_id = uuid4()
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="Fox photography",
                content="A fox in a forest.",
            )
        )

        session.add(
            Image(
                id=image_id,
                source_url="https://example.com/wolf.jpg",
                filename="wolf.jpg",
                mime_type="image/jpeg",
            )
        )

        await session.flush()

        session.add_all(
            [
                Embedding(
                    post_id=post_id,
                    model="recommendation-test-mismatch",
                    dimensions=3,
                    vector=[1.0, 0.0, 0.0],
                ),
                Embedding(
                    image_id=image_id,
                    model="recommendation-test-mismatch",
                    dimensions=3,
                    vector=[1.0, 0.0, 0.0],
                ),
                ImageMetadata(
                    image_id=image_id,
                    subject="wolf",
                    category="animal",
                    attributes="fur, wild",
                    caption="A wolf in a forest.",
                    confidence=0.95,
                ),
            ]
        )

        await session.commit()

        results = await generate_recommendations(
            session,
            post_id=post_id,
            expected_subject="fox",
            expected_category="animal",
            model="recommendation-test-mismatch",
            limit=10,
        )

        assert len(results) == 1
        assert results[0].decision == "rejected"
        assert "Subject mismatch" in results[0].explanation


@pytest.mark.asyncio
async def test_generate_recommendations_rejects_low_confidence_image():
    post_id = uuid4()
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="Fox photography",
                content="A fox in a forest.",
            )
        )

        session.add(
            Image(
                id=image_id,
                source_url="https://example.com/low-confidence.jpg",
                filename="low-confidence.jpg",
                mime_type="image/jpeg",
            )
        )

        await session.flush()

        session.add_all(
            [
                Embedding(
                    post_id=post_id,
                    model="recommendation-test-confidence",
                    dimensions=3,
                    vector=[1.0, 0.0, 0.0],
                ),
                Embedding(
                    image_id=image_id,
                    model="recommendation-test-confidence",
                    dimensions=3,
                    vector=[1.0, 0.0, 0.0],
                ),
                ImageMetadata(
                    image_id=image_id,
                    subject="fox",
                    category="animal",
                    attributes="fur",
                    caption="A fox.",
                    confidence=0.40,
                ),
            ]
        )

        await session.commit()

        results = await generate_recommendations(
            session,
            post_id=post_id,
            expected_subject="fox",
            expected_category="animal",
            model="recommendation-test-confidence",
            limit=10,
        )

        assert len(results) == 1
        assert results[0].decision == "rejected"
        assert "confidence" in results[0].explanation.lower()


@pytest.mark.asyncio
async def test_generate_recommendations_requires_post_embedding():
    post_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="No embedding",
                content="A post without an embedding.",
            )
        )

        await session.commit()

        with pytest.raises(
            ValueError,
            match="Post embedding not found",
        ):
            await generate_recommendations(
                session,
                post_id=post_id,
                expected_subject="fox",
                expected_category="animal",
                model="missing-model",
            )


@pytest.mark.asyncio
async def test_generate_recommendations_rolls_back_when_suggestion_creation_fails():
    post_id = uuid4()
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Post(
                id=post_id,
                title="Rollback test",
                content="A fox for rollback testing.",
            )
        )

        session.add(
            Image(
                id=image_id,
                source_url="https://example.com/rollback.jpg",
                filename="rollback.jpg",
                mime_type="image/jpeg",
            )
        )

        await session.flush()

        session.add_all(
            [
                Embedding(
                    post_id=post_id,
                    model="recommendation-test-rollback",
                    dimensions=3,
                    vector=[1.0, 0.0, 0.0],
                ),
                Embedding(
                    image_id=image_id,
                    model="recommendation-test-rollback",
                    dimensions=3,
                    vector=[1.0, 0.0, 0.0],
                ),
                ImageMetadata(
                    image_id=image_id,
                    subject="fox",
                    category="animal",
                    attributes="fur",
                    caption="A fox.",
                    confidence=0.95,
                ),
            ]
        )

        await session.commit()

        with pytest.MonkeyPatch.context() as monkeypatch:

            async def failing_create_suggestion(*args, **kwargs):
                raise RuntimeError("suggestion persistence failed")

            monkeypatch.setattr(
                "app.services.recommendation_service.create_suggestion",
                failing_create_suggestion,
            )

            with pytest.raises(
                RuntimeError,
                match="suggestion persistence failed",
            ):
                await generate_recommendations(
                    session,
                    post_id=post_id,
                    expected_subject="fox",
                    expected_category="animal",
                    model="recommendation-test-rollback",
                )

            await session.rollback()

        from app.repositories.suggestion_repository import (
            list_suggestions_for_post,
        )

        suggestions = await list_suggestions_for_post(
            session,
            post_id,
        )

        assert suggestions == []
