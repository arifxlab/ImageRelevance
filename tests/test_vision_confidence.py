from app.schemas.vision import VisionAnalysis
from app.services.vision_confidence import is_confident


def test_confidence_at_threshold_is_accepted():
    analysis = VisionAnalysis(
        subject="fox",
        category="animal",
        caption="A fox in a forest.",
        confidence=0.70,
    )

    assert is_confident(analysis) is True


def test_confidence_below_threshold_is_rejected():
    analysis = VisionAnalysis(
        subject="fox",
        category="animal",
        caption="A fox in a forest.",
        confidence=0.69,
    )

    assert is_confident(analysis) is False
