from app.domain.job import JobStatus
from app.domain.job_state import transition
from app.models.job import ProcessingJob


def queue_job(job: ProcessingJob) -> None:
    job.status = transition(
        JobStatus(job.status),
        JobStatus.QUEUED,
    ).value


def start_job(job: ProcessingJob) -> None:
    job.status = transition(
        JobStatus(job.status),
        JobStatus.PROCESSING,
    ).value


def complete_job(job: ProcessingJob) -> None:
    job.status = transition(
        JobStatus(job.status),
        JobStatus.COMPLETED,
    ).value


def fail_job(
    job: ProcessingJob,
    error_message: str,
) -> None:
    job.status = transition(
        JobStatus(job.status),
        JobStatus.FAILED,
    ).value
    job.error_message = error_message
