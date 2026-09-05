import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_create_post_endpoint():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/posts",
            json={
                "title": "Fox in the Forest",
                "content": "A fox walking through a forest.",
            },
        )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Fox in the Forest"
    assert data["content"] == "A fox walking through a forest."
    assert data["status"] == "active"
    assert "id" in data


@pytest.mark.asyncio
async def test_list_posts_endpoint():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        await client.post(
            "/posts",
            json={
                "title": "First Post",
                "content": "First post content.",
            },
        )

        await client.post(
            "/posts",
            json={
                "title": "Second Post",
                "content": "Second post content.",
            },
        )

        response = await client.get("/posts")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]["title"] == "First Post"
    assert data[1]["title"] == "Second Post"


@pytest.mark.asyncio
async def test_get_post_endpoint():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        create_response = await client.post(
            "/posts",
            json={
                "title": "Test Post",
                "content": "Test content.",
            },
        )

        assert create_response.status_code == 201

        post_id = create_response.json()["id"]

        response = await client.get(f"/posts/{post_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == post_id
    assert data["title"] == "Test Post"
    assert data["content"] == "Test content."


@pytest.mark.asyncio
async def test_get_missing_post_returns_404():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get(
            "/posts/00000000-0000-0000-0000-000000000000"
        )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_post_rejects_empty_title():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/posts",
            json={
                "title": "",
                "content": "Valid content.",
            },
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_post_rejects_empty_content():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/posts",
            json={
                "title": "Valid title",
                "content": "",
            },
        )

    assert response.status_code == 422

@pytest.mark.asyncio
async def test_create_post_hides_internal_error(monkeypatch):
    async def failing_create_post(*args, **kwargs):
        raise RuntimeError(
            "SECRET_DATABASE_PASSWORD_OR_INTERNAL_DETAILS"
        )

    monkeypatch.setattr(
        "app.api.posts.create_post",
        failing_create_post,
    )

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/posts",
            json={
                "title": "Internal Error Test",
                "content": "This should not expose internals.",
            },
        )

    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error."
    assert "SECRET_DATABASE_PASSWORD" not in response.text
@pytest.mark.asyncio
async def test_create_post_accepts_maximum_title_length():
    transport = ASGITransport(app=app)
    title = "x" * 255

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/posts",
            json={
                "title": title,
                "content": "Valid content.",
            },
        )

    assert response.status_code == 201
    assert response.json()["title"] == title


@pytest.mark.asyncio
async def test_create_post_rejects_oversized_title():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/posts",
            json={
                "title": "x" * 256,
                "content": "Valid content.",
            },
        )

    assert response.status_code == 422
