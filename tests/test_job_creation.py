import pytest
from sqlalchemy import delete

from app.db.session import AsyncSessionLocal
from app.domain.job import JobStatus
from app.models.job import ProcessingJob
from app.services.job_creation import create_or_get_job


@pytest.mark.asyncio
async def test_create_or_get_job_creates_new_job():
    key = "job-creation-new-001"

    async with AsyncSessionLocal() as session:
        job, created = await create_or_get_job(
            session=session,
            idempotency_key=key,
            total_items=10,
        )

        assert created is True
        assert job.idempotency_key == key
        assert job.status == JobStatus.QUEUED.value
        assert job.total_items == 10

        await session.execute(
            delete(ProcessingJob).where(
                ProcessingJob.idempotency_key == key
            )
        )
        await session.commit()


@pytest.mark.asyncio
async def test_create_or_get_job_returns_existing_job():
    key = "job-creation-existing-001"

    async with AsyncSessionLocal() as session:
        first_job, first_created = await create_or_get_job(
            session=session,
            idempotency_key=key,
            total_items=10,
        )

        second_job, second_created = await create_or_get_job(
            session=session,
            idempotency_key=key,
            total_items=99,
        )

        assert first_created is True
        assert second_created is False
        assert second_job.id == first_job.id
        assert second_job.total_items == 10

        await session.execute(
            delete(ProcessingJob).where(
                ProcessingJob.idempotency_key == key
            )
        )
        await session.commit()


@pytest.mark.asyncio
async def test_create_or_get_job_handles_unique_constraint_race(
    monkeypatch,
):
    key = "job-creation-race-001"

    async with AsyncSessionLocal() as session:
        existing_job = ProcessingJob(
            idempotency_key=key,
            status=JobStatus.QUEUED.value,
            total_items=7,
        )

        session.add(existing_job)
        await session.commit()

        original_create_job = __import__(
            "app.services.job_creation",
            fromlist=["create_job"],
        ).create_job

        async def conflicting_create_job(session, job):
            await original_create_job(session, job)

        monkeypatch.setattr(
            "app.services.job_creation.create_job",
            conflicting_create_job,
        )

        job, created = await create_or_get_job(
            session=session,
            idempotency_key=key,
            total_items=99,
        )

        assert created is False
        assert job.id == existing_job.id
        assert job.total_items == 7

        await session.execute(
            delete(ProcessingJob).where(
                ProcessingJob.idempotency_key == key
            )
        )
        await session.commit()
