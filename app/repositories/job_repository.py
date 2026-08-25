from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import ProcessingJob


async def get_job(
    session: AsyncSession,
    job_id: UUID,
) -> ProcessingJob | None:
    return await session.get(ProcessingJob, job_id)


async def get_job_by_idempotency_key(
    session: AsyncSession,
    idempotency_key: str,
) -> ProcessingJob | None:
    result = await session.execute(
        select(ProcessingJob).where(
            ProcessingJob.idempotency_key == idempotency_key
        )
    )

    return result.scalar_one_or_none()


async def create_job(
    session: AsyncSession,
    job: ProcessingJob,
) -> ProcessingJob:
    session.add(job)
    await session.flush()
    return job
