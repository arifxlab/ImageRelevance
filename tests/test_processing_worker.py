import asyncio
from unittest.mock import patch
from uuid import uuid4

import pytest
from celery.exceptions import Retry

from app.db.session import AsyncSessionLocal
from app.domain.job import JobStatus
from app.models.job import ProcessingJob
from app.workers.errors import RetryableProcessingError
from app.workers.processing import (
    SAFE_FAILURE_MESSAGE,
    _process_batch,
    process_batch,
)


def test_process_batch_task_configuration():
    assert process_batch.name == "image_relevance.process_batch"
    assert process_batch.max_retries == 3
    assert process_batch.default_retry_delay == 5


@pytest.mark.asyncio
async def test_process_batch_moves_job_to_completed():
    job_id = uuid4()

    async with AsyncSessionLocal() as session:
        job = ProcessingJob(
            id=job_id,
            idempotency_key=f"worker-test-{job_id}",
            status=JobStatus.QUEUED.value,
            total_items=5,
            processed_items=0,
            failed_items=0,
        )

        session.add(job)
        await session.commit()

    result = await _process_batch(str(job_id))

    assert result == {
        "job_id": str(job_id),
        "status": JobStatus.COMPLETED.value,
        "total_items": 5,
        "processed_items": 5,
        "failed_items": 0,
    }

    async with AsyncSessionLocal() as session:
        persisted = await session.get(ProcessingJob, job_id)

        assert persisted is not None
        assert persisted.status == JobStatus.COMPLETED.value
        assert persisted.total_items == 5
        assert persisted.processed_items == 5
        assert persisted.failed_items == 0


@pytest.mark.asyncio
async def test_process_batch_rejects_missing_job():
    missing_job_id = str(uuid4())

    with pytest.raises(
        ValueError,
        match=f"Processing job not found: {missing_job_id}",
    ):
        await _process_batch(missing_job_id)


def test_process_batch_retries_retryable_failure():
    job_id = str(uuid4())
    retry_error = RetryableProcessingError("vision provider unavailable")

    with (
        patch(
            "app.workers.processing._process_batch",
            side_effect=retry_error,
        ),
        patch.object(
            process_batch,
            "retry",
            side_effect=Retry(),
        ) as mock_retry,
    ):
        with pytest.raises(Retry):
            process_batch.run(job_id)

        mock_retry.assert_called_once()

        retry_kwargs = mock_retry.call_args.kwargs

        assert retry_kwargs["countdown"] == 5
        assert retry_kwargs["exc"] is retry_error


def test_process_batch_does_not_retry_missing_job():
    job_id = str(uuid4())

    with (
        patch(
            "app.workers.processing._process_batch",
            side_effect=ValueError(f"Processing job not found: {job_id}"),
        ),
        patch.object(
            process_batch,
            "retry",
        ) as mock_retry,
    ):
        with pytest.raises(
            ValueError,
            match=f"Processing job not found: {job_id}",
        ):
            process_batch.run(job_id)

        mock_retry.assert_not_called()


def test_process_batch_persists_safe_failure_after_retries_exhausted():
    job_id = uuid4()
    internal_error = "vision provider unavailable"

    async def create_job():
        async with AsyncSessionLocal() as session:
            job = ProcessingJob(
                id=job_id,
                idempotency_key=f"worker-retry-final-{job_id}",
                status=JobStatus.PROCESSING.value,
                total_items=5,
                processed_items=2,
                failed_items=0,
            )

            session.add(job)
            await session.commit()

    asyncio.run(create_job())

    with (
        patch(
            "app.workers.processing._process_batch",
            side_effect=RetryableProcessingError(internal_error),
        ),
        patch.object(
            process_batch.request,
            "retries",
            3,
        ),
        pytest.raises(
            RetryableProcessingError,
            match=internal_error,
        ),
    ):
        process_batch.run(str(job_id))

    async def verify_failed_job():
        async with AsyncSessionLocal() as session:
            persisted = await session.get(ProcessingJob, job_id)

            assert persisted is not None
            assert persisted.status == JobStatus.FAILED.value
            assert persisted.error_message == SAFE_FAILURE_MESSAGE
            assert internal_error not in persisted.error_message
            assert persisted.failed_items == 3

    asyncio.run(verify_failed_job())


def test_process_batch_does_not_retry_malformed_job_id():
    malformed_job_id = "not-a-valid-uuid"

    with patch.object(
        process_batch,
        "retry",
    ) as mock_retry:
        with pytest.raises(
            ValueError,
            match="badly formed hexadecimal UUID string",
        ):
            process_batch.run(malformed_job_id)

        mock_retry.assert_not_called()
