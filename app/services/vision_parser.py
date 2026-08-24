from typing import Any

from pydantic import ValidationError

from app.schemas.vision import VisionAnalysis


class InvalidVisionOutputError(ValueError):
    """Raised when a vision provider returns invalid structured output."""


def parse_vision_output(payload: Any) -> VisionAnalysis:
    try:
        return VisionAnalysis.model_validate(payload)
    except ValidationError as exc:
        raise InvalidVisionOutputError(
            "Vision provider returned invalid structured output."
        ) from exc
