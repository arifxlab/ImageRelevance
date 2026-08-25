import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_health_endpoint():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_create_job_endpoint():
    transport = ASGITransport(app=app)
    key = "api-test-create-001"

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/jobs",
            json={
                "idempotency_key": key,
                "total_items": 10,
            },
        )

    assert response.status_code == 201

    data = response.json()

    assert data["idempotency_key"] == key
    assert data["status"] == "queued"
    assert data["total_items"] == 10
    assert data["processed_items"] == 0
    assert data["failed_items"] == 0


@pytest.mark.asyncio
async def test_create_job_is_idempotent():
    transport = ASGITransport(app=app)
    key = "api-test-idempotent-001"

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        first = await client.post(
            "/jobs",
            json={
                "idempotency_key": key,
                "total_items": 5,
            },
        )

        second = await client.post(
            "/jobs",
            json={
                "idempotency_key": key,
                "total_items": 999,
            },
        )

    assert first.status_code == 201
    assert second.status_code == 201

    first_data = first.json()
    second_data = second.json()

    assert second_data["id"] == first_data["id"]
    assert second_data["total_items"] == 5


@pytest.mark.asyncio
async def test_get_job_endpoint():
    transport = ASGITransport(app=app)
    key = "api-test-get-001"

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        create_response = await client.post(
            "/jobs",
            json={
                "idempotency_key": key,
                "total_items": 7,
            },
        )

        job_id = create_response.json()["id"]

        response = await client.get(f"/jobs/{job_id}")

    assert response.status_code == 200
    assert response.json()["id"] == job_id
    assert response.json()["total_items"] == 7


@pytest.mark.asyncio
async def test_get_missing_job_returns_404():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get(
            "/jobs/00000000-0000-0000-0000-000000000000"
        )

    assert response.status_code == 404
