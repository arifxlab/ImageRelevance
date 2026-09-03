from enum import StrEnum


class ReviewDecision(StrEnum):
    APPROVE = "approved"
    REJECT = "rejected"


class SuggestionStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
