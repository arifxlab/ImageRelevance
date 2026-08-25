from unittest.mock import Mock, patch
from uuid import uuid4

from app.services.job_dispatch import dispatch_processing_job


def test_dispatch_processing_job():
    job_id = uuid4()
    celery_result = Mock(id="celery-task-123")

    with patch(
        "app.services.job_dispatch.process_batch.delay",
        return_value=celery_result,
    ) as mock_delay:
        result = dispatch_processing_job(job_id)

    assert result == "celery-task-123"
    mock_delay.assert_called_once_with(str(job_id))
