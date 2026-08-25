from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    """Contract for text embedding providers."""

    @abstractmethod
    async def embed_text(
        self,
        text: str,
    ) -> list[float]:
        """Generate an embedding vector for text."""
        raise NotImplementedError
