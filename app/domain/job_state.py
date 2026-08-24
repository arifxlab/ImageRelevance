from app.domain.job import JobStatus


ALLOWED_TRANSITIONS: dict[JobStatus, set[JobStatus]] = {
    JobStatus.PENDING: {
        JobStatus.QUEUED,
    },
    JobStatus.QUEUED: {
        JobStatus.PROCESSING,
        JobStatus.FAILED,
    },
    JobStatus.PROCESSING: {
        JobStatus.COMPLETED,
        JobStatus.FAILED,
    },
    JobStatus.COMPLETED: set(),
    JobStatus.FAILED: set(),
}


def can_transition(
    current: JobStatus,
    target: JobStatus,
) -> bool:
    return target in ALLOWED_TRANSITIONS[current]


def transition(
    current: JobStatus,
    target: JobStatus,
) -> JobStatus:
    if not can_transition(current, target):
        raise ValueError(
            f"Invalid job state transition: "
            f"{current.value} -> {target.value}"
        )

    return target
