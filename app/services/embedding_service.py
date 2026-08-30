from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.providers.embedding import EmbeddingProvider
from app.providers.errors import EmbeddingProviderResponseError
from app.repositories.embedding_repository import create_post_embedding


class EmbeddingService:
    """Application service for generating text embeddings."""

    def __init__(self, provider: EmbeddingProvider) -> None:
        self.provider = provider

    async def embed_caption(self, caption: str) -> list[float]:
        """Generate an embedding for an image caption."""
        return await self._embed_text(caption, "Caption")

    async def embed_post(
        self,
        session: AsyncSession,
        post_id: UUID,
        content: str,
        model: str,
    ):
        """Generate and persist an embedding for a post."""
        vector = await self._embed_text(content, "Post")

        return await create_post_embedding(
            session,
            post_id=post_id,
            model=model,
            vector=vector,
        )

    async def _embed_text(
        self,
        text: str,
        label: str,
    ) -> list[float]:
        if not text.strip():
            if label == "Caption":
                raise ValueError("Caption must not be empty.")

            raise ValueError("Post text must not be empty.")

        vector = await self.provider.embed_text(text)

        if not vector:
            raise EmbeddingProviderResponseError(
                "Embedding provider returned an empty vector."
            )

        if not all(isinstance(value, (int, float)) for value in vector):
            raise EmbeddingProviderResponseError(
                "Embedding provider returned a non-numeric vector."
            )

        return [float(value) for value in vector]
