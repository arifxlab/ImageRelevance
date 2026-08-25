import asyncio
from uuid import UUID

from celery import Task

from app.db.session import AsyncSessionLocal
from app.models.job import ProcessingJob
from app.services.job_service import (
    complete_job,
    fail_job,
    start_job,
)
from app.workers.celery_app import celery_app
from app.workers.errors import RetryableProcessingError


class ProcessingTask(Task):
    autoretry_for = ()
    max_retries = 3
    default_retry_delay = 5


async def _process_batch(job_id: str) -> dict[str, object]:
    job_uuid = UUID(job_id)

    async with AsyncSessionLocal() as session:
        job = await session.get(ProcessingJob, job_uuid)

        if job is None:
            raise ValueError(f"Processing job not found: {job_id}")

        start_job(job)
        await session.commit()

        try:
            job.processed_items = job.total_items
            job.failed_items = 0

            complete_job(job)
            await session.commit()

        except Exception as exc:
            await session.rollback()

            job = await session.get(ProcessingJob, job_uuid)

            if job is None:
                raise

            raise RetryableProcessingError(str(exc)) from exc

        return {
            "job_id": str(job.id),
            "status": job.status,
            "total_items": job.total_items,
            "processed_items": job.processed_items,
            "failed_items": job.failed_items,
        }


async def _mark_job_failed(
    job_id: str,
    error_message: str,
) -> None:
    job_uuid = UUID(job_id)

    async with AsyncSessionLocal() as session:
        job = await session.get(ProcessingJob, job_uuid)

        if job is None:
            return

        if job.status == "processing":
            fail_job(
                job,
                error_message=error_message,
            )

            job.failed_items = max(
                1,
                job.total_items - job.processed_items,
            )

            await session.commit()


@celery_app.task(
    bind=True,
    base=ProcessingTask,
    name="image_relevance.process_batch",
)
def process_batch(
    self,
    job_id: str,
) -> dict[str, object]:
    try:
        return asyncio.run(_process_batch(job_id))

    except ValueError:
        raise

    except RetryableProcessingError as exc:
        if self.request.retries >= self.max_retries:
            asyncio.run(
                _mark_job_failed(
                    job_id,
                    str(exc),
                )
            )
            raise

        raise self.retry(
            exc=exc,
            countdown=self.default_retry_delay,
        )
