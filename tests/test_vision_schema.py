import pytest
from pydantic import ValidationError

from app.schemas.vision import VisionAnalysis


def test_valid_vision_analysis():
    result = VisionAnalysis(
        subject="fox",
        category="animal",
        attributes=["orange fur", "four legs"],
        caption="A fox standing in a forest.",
        confidence=0.94,
        tags=["fox", "animal", "wildlife"],
    )

    assert result.subject == "fox"
    assert result.confidence == 0.94


def test_invalid_confidence_is_rejected():
    with pytest.raises(ValidationError):
        VisionAnalysis(
            subject="fox",
            category="animal",
            caption="A fox standing in a forest.",
            confidence=1.5,
        )


def test_empty_subject_is_rejected():
    with pytest.raises(ValidationError):
        VisionAnalysis(
            subject="",
            category="animal",
            caption="A fox standing in a forest.",
            confidence=0.94,
        )
