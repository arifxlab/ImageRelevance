from app.schemas.vision import VisionAnalysis


MIN_VISION_CONFIDENCE = 0.70


def is_confident(analysis: VisionAnalysis) -> bool:
    return analysis.confidence >= MIN_VISION_CONFIDENCE
