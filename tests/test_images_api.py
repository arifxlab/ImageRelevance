from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.images import get_session
from app.db.session import AsyncSessionLocal
from app.main import app
from app.models.image import Image


@pytest.fixture
def override_database_session():
    async def _get_session():
        async with AsyncSessionLocal() as session:
            yield session

    app.dependency_overrides[get_session] = _get_session

    yield

    app.dependency_overrides.pop(get_session, None)


@pytest.mark.asyncio
async def test_list_images_returns_empty_list(
    override_database_session,
):
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/images")

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["count"] == 0


@pytest.mark.asyncio
async def test_list_images_returns_images(
    override_database_session,
):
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

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/images")

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 2
    assert len(data["items"]) == 2

    returned_ids = {
        item["id"]
        for item in data["items"]
    }

    assert str(first_id) in returned_ids
    assert str(second_id) in returned_ids


@pytest.mark.asyncio
async def test_list_images_respects_limit(
    override_database_session,
):
    async with AsyncSessionLocal() as session:
        for index in range(5):
            session.add(
                Image(
                    source_url=f"https://example.com/{index}.jpg",
                    filename=f"{index}.jpg",
                    mime_type="image/jpeg",
                )
            )

        await session.commit()

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get(
            "/images",
            params={"limit": 2},
        )

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 2
    assert len(data["items"]) == 2


@pytest.mark.asyncio
async def test_get_image_returns_image(
    override_database_session,
):
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        session.add(
            Image(
                id=image_id,
                source_url="https://example.com/test.jpg",
                filename="test.jpg",
                mime_type="image/jpeg",
            )
        )
        await session.commit()

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get(
            f"/images/{image_id}",
        )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == str(image_id)
    assert data["source_url"] == "https://example.com/test.jpg"
    assert data["filename"] == "test.jpg"
    assert data["mime_type"] == "image/jpeg"


@pytest.mark.asyncio
async def test_get_missing_image_returns_404(
    override_database_session,
):
    image_id = uuid4()

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get(
            f"/images/{image_id}",
        )

    assert response.status_code == 404

    assert response.json()["detail"] == (
        f"Image not found: {image_id}"
    )


@pytest.mark.asyncio
async def test_list_images_rejects_invalid_limit(
    override_database_session,
):
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get(
            "/images",
            params={"limit": 0},
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_images_rejects_limit_above_maximum(
    override_database_session,
):
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get(
            "/images",
            params={"limit": 101},
        )

    assert response.status_code == 422
