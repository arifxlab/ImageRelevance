import pytest
from uuid import uuid4

from app.db.session import AsyncSessionLocal
from app.models.post import Post
from app.providers.embedding import EmbeddingProvider
from app.providers.errors import (
    EmbeddingProviderResponseError,
    EmbeddingProviderUnavailableError,
)
from app.repositories.embedding_repository import get_embedding_for_post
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


@pytest.mark.asyncio
async def test_embed_post_generates_and_persists_embedding():
    post_id = uuid4()

    async with AsyncSessionLocal() as session:
        post = Post(
            id=post_id,
            title="Fox photography",
            content="A fox walking through a forest.",
        )

        session.add(post)
        await session.flush()

        service = EmbeddingService(SuccessfulEmbeddingProvider())

        embedding = await service.embed_post(
            session,
            post_id=post_id,
            content=post.content,
            model="test-embedding-model",
        )

        await session.commit()

        assert embedding.post_id == post_id
        assert embedding.model == "test-embedding-model"
        assert embedding.dimensions == 3
        assert embedding.vector == [0.1, 0.2, 0.3]

    async with AsyncSessionLocal() as session:
        stored_embedding = await get_embedding_for_post(
            session,
            post_id,
        )

        assert stored_embedding is not None
        assert stored_embedding.post_id == post_id
        assert stored_embedding.model == "test-embedding-model"
        assert stored_embedding.dimensions == 3
        assert stored_embedding.vector == [0.1, 0.2, 0.3]


@pytest.mark.asyncio
async def test_embed_post_rejects_empty_content():
    post_id = uuid4()

    async with AsyncSessionLocal() as session:
        service = EmbeddingService(SuccessfulEmbeddingProvider())

        with pytest.raises(ValueError, match="Post text must not be empty"):
            await service.embed_post(
                session,
                post_id=post_id,
                content="   ",
                model="test-embedding-model",
            )
