import pytest

from app.providers.embedding import EmbeddingProvider
from app.services.embedding_service import EmbeddingService


class FakeEmbeddingProvider(EmbeddingProvider):
    async def embed_text(self, text: str) -> list[float]:
        return [0.1, 0.2, 0.3]


@pytest.mark.asyncio
async def test_embed_caption_uses_provider():
    provider = FakeEmbeddingProvider()
    service = EmbeddingService(provider)

    result = await service.embed_caption("A red fox in snow.")

    assert result == [0.1, 0.2, 0.3]


@pytest.mark.asyncio
async def test_embed_caption_rejects_empty_caption():
    provider = FakeEmbeddingProvider()
    service = EmbeddingService(provider)

    with pytest.raises(ValueError, match="Caption must not be empty"):
        await service.embed_caption("   ")
