import pytest

from app.domain.job import JobStatus
from app.domain.job_state import can_transition, transition


def test_valid_job_transitions():
    assert can_transition(JobStatus.PENDING, JobStatus.QUEUED)
    assert can_transition(JobStatus.QUEUED, JobStatus.PROCESSING)
    assert can_transition(JobStatus.PROCESSING, JobStatus.COMPLETED)
    assert can_transition(JobStatus.PROCESSING, JobStatus.FAILED)


def test_invalid_job_transitions_are_rejected():
    assert not can_transition(JobStatus.COMPLETED, JobStatus.PROCESSING)
    assert not can_transition(JobStatus.FAILED, JobStatus.COMPLETED)
    assert not can_transition(JobStatus.PENDING, JobStatus.COMPLETED)


def test_transition_returns_target_state():
    assert (
        transition(JobStatus.PENDING, JobStatus.QUEUED)
        == JobStatus.QUEUED
    )


def test_invalid_transition_raises_error():
    with pytest.raises(ValueError, match="Invalid job state transition"):
        transition(JobStatus.COMPLETED, JobStatus.PROCESSING)
