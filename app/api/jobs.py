import logging
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.repositories.job_repository import get_job as repository_get_job
from app.schemas.job import CreateJobRequest, JobResponse
from app.services.job_creation import create_or_get_job
from app.services.job_dispatch import dispatch_processing_job
from app.services.job_service import fail_job

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/jobs", tags=["jobs"])


async def get_session():
    async with AsyncSessionLocal() as session:
        yield session


SessionDependency = Annotated[AsyncSession, Depends(get_session)]


def to_job_response(job) -> JobResponse:
    return JobResponse(
        id=job.id,
        idempotency_key=job.idempotency_key,
        status=job.status,
        total_items=job.total_items,
        processed_items=job.processed_items,
        failed_items=job.failed_items,
        retry_count=job.retry_count,
        error_message=job.error_message,
    )


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_job(
    payload: CreateJobRequest,
    session: SessionDependency,
) -> JobResponse:
    try:
        job, created = await create_or_get_job(
            session=session,
            idempotency_key=payload.idempotency_key,
            total_items=payload.total_items,
        )

        if created:
            try:
                dispatch_processing_job(job.id)
            except Exception:
                logger.exception(
                    "Failed to dispatch processing job %s",
                    job.id,
                )

                fail_job(
                    job,
                    error_message="Processing job dispatch failed.",
                )
                await session.commit()

                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Internal server error.",
                ) from None

    except HTTPException:
        raise

    except Exception:
        await session.rollback()
        logger.exception("Failed to create processing job")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error.",
        ) from None

    return to_job_response(job)


@router.get(
    "/{job_id}",
    response_model=JobResponse,
)
async def get_job(
    job_id: UUID,
    session: SessionDependency,
) -> JobResponse:
    job = await repository_get_job(session, job_id)

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Processing job not found: {job_id}",
        )

    return to_job_response(job)
