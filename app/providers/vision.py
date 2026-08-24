from abc import ABC, abstractmethod
from typing import Any


class VisionProvider(ABC):
    """Contract for image understanding providers."""

    @abstractmethod
    async def analyze_image(self, image_url: str) -> dict[str, Any]:
        """Analyze an image and return structured vision data."""
        raise NotImplementedError
