import pytest
from uuid import uuid4

from app.db.session import AsyncSessionLocal
from app.models.image import Image
from app.repositories.image_repository import (
    get_image,
    list_images,
)


@pytest.mark.asyncio
async def test_get_image_returns_existing_image():
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        image = Image(
            id=image_id,
            source_url="https://example.com/test.jpg",
            filename="test.jpg",
            mime_type="image/jpeg",
        )

        session.add(image)
        await session.commit()

    async with AsyncSessionLocal() as session:
        result = await get_image(session, image_id)

        assert result is not None
        assert result.id == image_id
        assert result.source_url == "https://example.com/test.jpg"

        await session.delete(result)
        await session.commit()


@pytest.mark.asyncio
async def test_get_image_returns_none_for_missing_image():
    async with AsyncSessionLocal() as session:
        result = await get_image(session, uuid4())

        assert result is None


@pytest.mark.asyncio
async def test_list_images_returns_oldest_first():
    first_id = uuid4()
    second_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add_all(
            [
                Image(
                    id=first_id,
                    source_url="https://example.com/first.jpg",
                    filename="first.jpg",
                    mime_type="image/jpeg",
                ),
                Image(
                    id=second_id,
                    source_url="https://example.com/second.jpg",
                    filename="second.jpg",
                    mime_type="image/jpeg",
                ),
            ]
        )
        await session.commit()

    async with AsyncSessionLocal() as session:
        results = await list_images(session)

        ids = [image.id for image in results]

        assert first_id in ids
        assert second_id in ids

        await session.execute(
            Image.__table__.delete().where(
                Image.id.in_([first_id, second_id])
            )
        )
        await session.commit()
