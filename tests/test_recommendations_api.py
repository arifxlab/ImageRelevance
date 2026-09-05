from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_generate_recommendations_rejects_zero_limit():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/posts/{uuid4()}/recommendations",
            json={
                "expected_subject": "fox",
                "expected_category": "animal",
                "model": "test-model",
                "limit": 0,
            },
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_generate_recommendations_rejects_limit_above_maximum():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/posts/{uuid4()}/recommendations",
            json={
                "expected_subject": "fox",
                "expected_category": "animal",
                "model": "test-model",
                "limit": 101,
            },
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_generate_recommendations_rejects_empty_subject():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/posts/{uuid4()}/recommendations",
            json={
                "expected_subject": "",
                "expected_category": "animal",
                "model": "test-model",
            },
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_generate_recommendations_rejects_empty_category():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/posts/{uuid4()}/recommendations",
            json={
                "expected_subject": "fox",
                "expected_category": "",
                "model": "test-model",
            },
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_generate_recommendations_rejects_empty_model():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/posts/{uuid4()}/recommendations",
            json={
                "expected_subject": "fox",
                "expected_category": "animal",
                "model": "",
            },
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_generate_recommendations_returns_404_for_missing_post():
    post_id = uuid4()
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/posts/{post_id}/recommendations",
            json={
                "expected_subject": "fox",
                "expected_category": "animal",
                "model": "test-model",
            },
        )

    assert response.status_code == 404
    assert response.json()["detail"] == f"Post not found: {post_id}"

