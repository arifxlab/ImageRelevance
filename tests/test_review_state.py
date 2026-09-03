import pytest

from app.domain.review import SuggestionStatus
from app.domain.review_state import (
    can_transition,
    transition,
)


def test_pending_can_be_approved():
    assert can_transition(
        SuggestionStatus.PENDING,
        SuggestionStatus.APPROVED,
    )


def test_pending_can_be_rejected():
    assert can_transition(
        SuggestionStatus.PENDING,
        SuggestionStatus.REJECTED,
    )


def test_approved_cannot_be_rejected():
    assert not can_transition(
        SuggestionStatus.APPROVED,
        SuggestionStatus.REJECTED,
    )


def test_rejected_cannot_be_approved():
    assert not can_transition(
        SuggestionStatus.REJECTED,
        SuggestionStatus.APPROVED,
    )


def test_approved_is_terminal():
    with pytest.raises(ValueError, match="Invalid suggestion state transition"):
        transition(
            SuggestionStatus.APPROVED,
            SuggestionStatus.REJECTED,
        )


def test_rejected_is_terminal():
    with pytest.raises(ValueError, match="Invalid suggestion state transition"):
        transition(
            SuggestionStatus.REJECTED,
            SuggestionStatus.APPROVED,
        )
