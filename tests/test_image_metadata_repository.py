from uuid import uuid4

import pytest

from app.db.session import AsyncSessionLocal
from app.models.image import Image
from app.models.image_metadata import ImageMetadata
from app.repositories.image_metadata_repository import get_image_metadata


@pytest.mark.asyncio
async def test_get_image_metadata_returns_existing_metadata():
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Image(
                id=image_id,
                source_url="https://example.com/metadata.jpg",
                filename="metadata.jpg",
                mime_type="image/jpeg",
            )
        )

        await session.flush()

        metadata = ImageMetadata(
            image_id=image_id,
            subject="fox",
            category="animal",
            attributes="wildlife,forest",
            caption="A fox in a forest.",
            confidence=0.95,
        )

        session.add(metadata)
        await session.commit()

    async with AsyncSessionLocal() as session:
        result = await get_image_metadata(session, image_id)

        assert result is not None
        assert result.image_id == image_id
        assert result.subject == "fox"
        assert result.category == "animal"
        assert result.caption == "A fox in a forest."
        assert result.confidence == 0.95


@pytest.mark.asyncio
async def test_get_image_metadata_returns_none_for_missing_metadata():
    async with AsyncSessionLocal() as session:
        result = await get_image_metadata(session, uuid4())

        assert result is None


@pytest.mark.asyncio
async def test_get_image_metadata_returns_correct_metadata_for_image():
    first_image_id = uuid4()
    second_image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add_all(
            [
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

        session.add_all(
            [
                ImageMetadata(
                    image_id=first_image_id,
                    subject="fox",
                    category="animal",
                    attributes="wildlife",
                    caption="A fox.",
                    confidence=0.90,
                ),
                ImageMetadata(
                    image_id=second_image_id,
                    subject="car",
                    category="vehicle",
                    attributes="road",
                    caption="A car.",
                    confidence=0.92,
                ),
            ]
        )

        await session.commit()

    async with AsyncSessionLocal() as session:
        result = await get_image_metadata(
            session,
            second_image_id,
        )

        assert result is not None
        assert result.image_id == second_image_id
        assert result.subject == "car"
        assert result.category == "vehicle"
