from uuid import uuid4

import pytest
from sqlalchemy import delete

from app.db.session import AsyncSessionLocal
from app.models.job import ProcessingJob
from app.repositories.job_repository import (
    create_job,
    get_job,
    get_job_by_idempotency_key,
)


@pytest.mark.asyncio
async def test_create_and_get_job():
    job_id = uuid4()
    idempotency_key = f"repository-test-{job_id}"

    async with AsyncSessionLocal() as session:
        job = ProcessingJob(
            id=job_id,
            idempotency_key=idempotency_key,
            total_items=10,
        )

        created = await create_job(session, job)
        await session.commit()

        assert created.id == job_id
        assert created.idempotency_key == idempotency_key

    async with AsyncSessionLocal() as session:
        persisted = await get_job(session, job_id)

        assert persisted is not None
        assert persisted.id == job_id
        assert persisted.idempotency_key == idempotency_key
        assert persisted.total_items == 10

        await session.execute(
            delete(ProcessingJob).where(
                ProcessingJob.id == job_id
            )
        )
        await session.commit()


@pytest.mark.asyncio
async def test_get_job_returns_none_for_missing_job():
    async with AsyncSessionLocal() as session:
        result = await get_job(session, uuid4())

        assert result is None


@pytest.mark.asyncio
async def test_get_job_by_idempotency_key():
    job_id = uuid4()
    idempotency_key = f"repository-idempotency-{job_id}"

    async with AsyncSessionLocal() as session:
        job = ProcessingJob(
            id=job_id,
            idempotency_key=idempotency_key,
            total_items=3,
        )

        await create_job(session, job)
        await session.commit()

    async with AsyncSessionLocal() as session:
        persisted = await get_job_by_idempotency_key(
            session,
            idempotency_key,
        )

        assert persisted is not None
        assert persisted.id == job_id
        assert persisted.idempotency_key == idempotency_key

        await session.execute(
            delete(ProcessingJob).where(
                ProcessingJob.id == job_id
            )
        )
        await session.commit()


@pytest.mark.asyncio
async def test_get_job_by_idempotency_key_returns_none_when_missing():
    async with AsyncSessionLocal() as session:
        result = await get_job_by_idempotency_key(
            session,
            "repository-key-that-does-not-exist",
        )

        assert result is None
