import pytest

from app.providers.embedding import EmbeddingProvider
from app.providers.errors import (
    EmbeddingProviderResponseError,
    EmbeddingProviderUnavailableError,
)
from app.services.embedding_service import EmbeddingService


class SuccessfulEmbeddingProvider(EmbeddingProvider):
    async def embed_text(self, text: str) -> list[float]:
        return [0.1, 0.2, 0.3]


class EmptyEmbeddingProvider(EmbeddingProvider):
    async def embed_text(self, text: str) -> list[float]:
        return []


class InvalidEmbeddingProvider(EmbeddingProvider):
    async def embed_text(self, text: str) -> list[float]:
        return [0.1, "invalid", 0.3]


class UnavailableEmbeddingProvider(EmbeddingProvider):
    async def embed_text(self, text: str) -> list[float]:
        raise EmbeddingProviderUnavailableError(
            "Embedding provider unavailable."
        )


@pytest.mark.asyncio
async def test_embed_caption_returns_valid_vector():
    service = EmbeddingService(SuccessfulEmbeddingProvider())

    result = await service.embed_caption("A fox in a forest.")

    assert result == [0.1, 0.2, 0.3]


@pytest.mark.asyncio
async def test_embed_caption_rejects_empty_caption():
    service = EmbeddingService(SuccessfulEmbeddingProvider())

    with pytest.raises(ValueError, match="Caption must not be empty"):
        await service.embed_caption("   ")


@pytest.mark.asyncio
async def test_embed_caption_rejects_empty_provider_response():
    service = EmbeddingService(EmptyEmbeddingProvider())

    with pytest.raises(
        EmbeddingProviderResponseError,
        match="empty vector",
    ):
        await service.embed_caption("A fox in a forest.")


@pytest.mark.asyncio
async def test_embed_caption_rejects_non_numeric_vector():
    service = EmbeddingService(InvalidEmbeddingProvider())

    with pytest.raises(
        EmbeddingProviderResponseError,
        match="non-numeric vector",
    ):
        await service.embed_caption("A fox in a forest.")


@pytest.mark.asyncio
async def test_embed_caption_propagates_provider_unavailable_error():
    service = EmbeddingService(UnavailableEmbeddingProvider())

    with pytest.raises(EmbeddingProviderUnavailableError):
        await service.embed_caption("A fox in a forest.")
