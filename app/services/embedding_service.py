from app.providers.embedding import EmbeddingProvider


class EmbeddingService:
    """Application service for generating text embeddings."""

    def __init__(self, provider: EmbeddingProvider) -> None:
        self.provider = provider

    async def embed_caption(self, caption: str) -> list[float]:
        """Generate an embedding for an image caption."""
        if not caption.strip():
            raise ValueError("Caption must not be empty.")

        return await self.provider.embed_text(caption)
