from dataclasses import dataclass

from app.schemas.vision import VisionAnalysis

MIN_SIMILARITY = 0.70
MIN_CONFIDENCE = 0.70


@dataclass(frozen=True)
class GuardResult:
    accepted: bool
    reason: str


def evaluate_candidate(
    *,
    similarity: float,
    image_analysis: VisionAnalysis,
    expected_subject: str,
    expected_category: str,
) -> GuardResult:
    """Evaluate whether an image is a safe semantic match for a post."""

    if similarity < MIN_SIMILARITY:
        return GuardResult(
            accepted=False,
            reason=(
                f"Similarity score {similarity:.2f} is below "
                f"the minimum threshold of {MIN_SIMILARITY:.2f}."
            ),
        )

    if image_analysis.confidence < MIN_CONFIDENCE:
        return GuardResult(
            accepted=False,
            reason=(
                f"Vision confidence {image_analysis.confidence:.2f} is below "
                f"the minimum threshold of {MIN_CONFIDENCE:.2f}."
            ),
        )

    if (
        image_analysis.subject.strip().casefold()
        != expected_subject.strip().casefold()
    ):
        return GuardResult(
            accepted=False,
            reason=(
                f"Subject mismatch: expected '{expected_subject}', "
                f"but the image was classified as "
                f"'{image_analysis.subject}'."
            ),
        )

    if (
        image_analysis.category.strip().casefold()
        != expected_category.strip().casefold()
    ):
        return GuardResult(
            accepted=False,
            reason=(
                f"Category mismatch: expected '{expected_category}', "
                f"but the image was classified as "
                f"'{image_analysis.category}'."
            ),
        )

    return GuardResult(
        accepted=True,
        reason="Image passed similarity, subject, category, and confidence checks.",
    )
