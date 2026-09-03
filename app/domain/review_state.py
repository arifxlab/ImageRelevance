from app.domain.review import SuggestionStatus

ALLOWED_TRANSITIONS: dict[
    SuggestionStatus,
    set[SuggestionStatus],
] = {
    SuggestionStatus.PENDING: {
        SuggestionStatus.APPROVED,
        SuggestionStatus.REJECTED,
    },
    SuggestionStatus.APPROVED: set(),
    SuggestionStatus.REJECTED: set(),
}


def can_transition(
    current: SuggestionStatus,
    target: SuggestionStatus,
) -> bool:
    return target in ALLOWED_TRANSITIONS[current]


def transition(
    current: SuggestionStatus,
    target: SuggestionStatus,
) -> SuggestionStatus:
    if not can_transition(current, target):
        raise ValueError(
            f"Invalid suggestion state transition: "
            f"{current.value} -> {target.value}"
        )

    return target
