class RetryableProcessingError(Exception):
    """Raised when a processing failure should be retried by Celery."""
