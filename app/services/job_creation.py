from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.job import JobStatus
from app.models.job import ProcessingJob
from app.repositories.job_repository import (
    create_job,
    get_job_by_idempotency_key,
)
from app.services.job_service import queue_job


async def create_or_get_job(
    session: AsyncSession,
    idempotency_key: str,
    total_items: int,
) -> tuple[ProcessingJob, bool]:
    existing_job = await get_job_by_idempotency_key(
        session,
        idempotency_key,
    )

    if existing_job is not None:
        return existing_job, False

    job = ProcessingJob(
        idempotency_key=idempotency_key,
        status=JobStatus.PENDING.value,
        total_items=total_items,
    )

    queue_job(job)

    try:
        await create_job(session, job)
        await session.commit()
    except IntegrityError:
        await session.rollback()

        existing_job = await get_job_by_idempotency_key(
            session,
            idempotency_key,
        )

        if existing_job is None:
            raise

        return existing_job, False

    return job, True
