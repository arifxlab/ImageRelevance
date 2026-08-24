import pytest

from app.domain.job import JobStatus
from app.models.job import ProcessingJob
from app.services.job_service import (
    complete_job,
    fail_job,
    queue_job,
    start_job,
)


def test_queue_job():
    job = ProcessingJob(status=JobStatus.PENDING.value)

    queue_job(job)

    assert job.status == JobStatus.QUEUED.value


def test_start_job():
    job = ProcessingJob(status=JobStatus.QUEUED.value)

    start_job(job)

    assert job.status == JobStatus.PROCESSING.value


def test_complete_job():
    job = ProcessingJob(status=JobStatus.PROCESSING.value)

    complete_job(job)

    assert job.status == JobStatus.COMPLETED.value


def test_fail_job_records_error():
    job = ProcessingJob(status=JobStatus.PROCESSING.value)

    fail_job(job, "Vision provider unavailable")

    assert job.status == JobStatus.FAILED.value
    assert job.error_message == "Vision provider unavailable"


def test_completed_job_cannot_restart():
    job = ProcessingJob(status=JobStatus.COMPLETED.value)

    with pytest.raises(ValueError):
        start_job(job)
