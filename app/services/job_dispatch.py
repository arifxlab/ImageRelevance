from uuid import UUID

from app.workers.processing import process_batch


def dispatch_processing_job(job_id: UUID) -> str:
    result = process_batch.delay(str(job_id))
    return result.id
