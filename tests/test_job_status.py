from app.domain.job import JobStatus


def test_job_status_values():
    assert JobStatus.PENDING.value == "pending"
    assert JobStatus.QUEUED.value == "queued"
    assert JobStatus.PROCESSING.value == "processing"
    assert JobStatus.COMPLETED.value == "completed"
    assert JobStatus.FAILED.value == "failed"


def test_job_status_is_string_compatible():
    assert JobStatus.COMPLETED == "completed"
