from app.providers.embedding import EmbeddingProvider
from app.providers.errors import EmbeddingProviderResponseError


class EmbeddingService:
    """Application service for generating text embeddings."""

    def __init__(self, provider: EmbeddingProvider) -> None:
        self.provider = provider

    async def embed_caption(self, caption: str) -> list[float]:
        """Generate an embedding for an image caption."""
        if not caption.strip():
            raise ValueError("Caption must not be empty.")

        vector = await self.provider.embed_text(caption)

        if not vector:
            raise EmbeddingProviderResponseError(
                "Embedding provider returned an empty vector."
            )

        if not all(isinstance(value, (int, float)) for value in vector):
            raise EmbeddingProviderResponseError(
                "Embedding provider returned a non-numeric vector."
            )

        return [float(value) for value in vector]
