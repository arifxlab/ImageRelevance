import pytest

from app.schemas.vision import VisionAnalysis
from app.services.vision_parser import (
    InvalidVisionOutputError,
    parse_vision_output,
)


def test_valid_output_is_parsed():
    result = parse_vision_output(
        {
            "subject": "fox",
            "category": "animal",
            "attributes": ["orange fur"],
            "caption": "A fox in a forest.",
            "confidence": 0.94,
            "tags": ["fox", "wildlife"],
        }
    )

    assert isinstance(result, VisionAnalysis)
    assert result.subject == "fox"


def test_invalid_output_is_rejected():
    with pytest.raises(InvalidVisionOutputError):
        parse_vision_output(
            {
                "subject": "fox",
                "category": "animal",
                "caption": "",
                "confidence": 1.5,
            }
        )
