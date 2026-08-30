
from app.domain.mismatch_guard import evaluate_candidate
from app.schemas.vision import VisionAnalysis


def make_analysis(
    *,
    subject: str = "fox",
    category: str = "animal",
    confidence: float = 0.90,
) -> VisionAnalysis:
    return VisionAnalysis(
        subject=subject,
        category=category,
        attributes=["wildlife"],
        caption=f"A {subject} in a forest.",
        confidence=confidence,
        tags=[subject, "forest"],
    )


def test_accepts_valid_candidate():
    result = evaluate_candidate(
        similarity=0.92,
        image_analysis=make_analysis(),
        expected_subject="fox",
        expected_category="animal",
    )

    assert result.accepted is True
    assert "passed" in result.reason


def test_rejects_low_similarity():
    result = evaluate_candidate(
        similarity=0.60,
        image_analysis=make_analysis(),
        expected_subject="fox",
        expected_category="animal",
    )

    assert result.accepted is False
    assert "Similarity score" in result.reason


def test_rejects_low_confidence():
    result = evaluate_candidate(
        similarity=0.92,
        image_analysis=make_analysis(confidence=0.50),
        expected_subject="fox",
        expected_category="animal",
    )

    assert result.accepted is False
    assert "confidence" in result.reason.lower()


def test_rejects_subject_mismatch():
    result = evaluate_candidate(
        similarity=0.92,
        image_analysis=make_analysis(subject="wolf"),
        expected_subject="fox",
        expected_category="animal",
    )

    assert result.accepted is False
    assert "Subject mismatch" in result.reason
    assert "fox" in result.reason
    assert "wolf" in result.reason


def test_rejects_category_mismatch():
    result = evaluate_candidate(
        similarity=0.92,
        image_analysis=make_analysis(category="vehicle"),
        expected_subject="fox",
        expected_category="animal",
    )

    assert result.accepted is False
    assert "Category mismatch" in result.reason


def test_subject_comparison_is_case_insensitive():
    result = evaluate_candidate(
        similarity=0.92,
        image_analysis=make_analysis(subject="Fox"),
        expected_subject="fox",
        expected_category="animal",
    )

    assert result.accepted is True


def test_category_comparison_is_case_insensitive():
    result = evaluate_candidate(
        similarity=0.92,
        image_analysis=make_analysis(category="Animal"),
        expected_subject="fox",
        expected_category="animal",
    )

    assert result.accepted is True


def test_fox_post_rejects_wolf_image():
    result = evaluate_candidate(
        similarity=0.95,
        image_analysis=make_analysis(subject="wolf"),
        expected_subject="fox",
        expected_category="animal",
    )

    assert result.accepted is False
    assert "wolf" in result.reason
    assert "fox" in result.reason


def test_no_confident_match_is_rejected():
    result = evaluate_candidate(
        similarity=0.69,
        image_analysis=make_analysis(confidence=0.69),
        expected_subject="fox",
        expected_category="animal",
    )

    assert result.accepted is False
