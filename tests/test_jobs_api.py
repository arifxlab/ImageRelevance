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

@pytest.mark.asyncio
async def test_create_job_hides_internal_error(monkeypatch):
    async def failing_create_or_get_job(*args, **kwargs):
        raise RuntimeError(
            "SECRET_DATABASE_PASSWORD_OR_INTERNAL_DETAILS"
        )

    monkeypatch.setattr(
        "app.api.jobs.create_or_get_job",
        failing_create_or_get_job,
    )

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/jobs",
            json={
                "idempotency_key": "api-test-internal-error-001",
                "total_items": 10,
            },
        )

    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error."
    assert "SECRET_DATABASE_PASSWORD" not in response.text

@pytest.mark.asyncio
async def test_create_job_handles_dispatch_failure(monkeypatch):
    def failing_dispatch(job_id):
        raise RuntimeError(
            "CELERY_BROKER_INTERNAL_FAILURE"
        )

    monkeypatch.setattr(
        "app.api.jobs.dispatch_processing_job",
        failing_dispatch,
    )

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/jobs",
            json={
                "idempotency_key": "api-test-dispatch-failure-001",
                "total_items": 10,
            },
        )

    assert response.status_code == 500
    assert response.json()["detail"] == "Internal server error."
    assert "CELERY_BROKER_INTERNAL_FAILURE" not in response.text

    from app.db.session import AsyncSessionLocal
    from app.repositories.job_repository import get_job_by_idempotency_key

    async with AsyncSessionLocal() as session:
        job = await get_job_by_idempotency_key(
            session,
            "api-test-dispatch-failure-001",
        )

        assert job is not None
        assert job.status == "failed"
        assert job.error_message == "Processing job dispatch failed."

@pytest.mark.asyncio
async def test_create_job_rejects_zero_total_items():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/jobs",
            json={
                "idempotency_key": "api-test-zero-items-001",
                "total_items": 0,
            },
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_job_rejects_negative_total_items():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/jobs",
            json={
                "idempotency_key": "api-test-negative-items-001",
                "total_items": -1,
            },
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_job_rejects_empty_idempotency_key():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/jobs",
            json={
                "idempotency_key": "",
                "total_items": 10,
            },
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_job_rejects_oversized_idempotency_key():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/jobs",
            json={
                "idempotency_key": "x" * 256,
                "total_items": 10,
            },
        )

    assert response.status_code == 422
