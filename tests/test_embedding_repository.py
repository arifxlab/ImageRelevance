import pytest
from uuid import uuid4

from app.db.session import AsyncSessionLocal
from app.models.embedding import Embedding
from app.models.image import Image
from app.models.post import Post
from app.repositories.embedding_repository import (
    create_image_embedding,
    get_embedding_for_image,
    get_embedding_for_post,
    list_image_embeddings,
    search_similar_images,
)


@pytest.mark.asyncio
async def test_get_embedding_for_image_returns_matching_embedding():
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        image = Image(
            id=image_id,
            source_url="https://example.com/test-image.jpg",
            filename="test-image.jpg",
            mime_type="image/jpeg",
        )

        session.add(image)
        await session.flush()

        embedding = Embedding(
            image_id=image_id,
            model="test-model",
            dimensions=3,
            vector=[0.1, 0.2, 0.3],
        )

        session.add(embedding)
        await session.commit()

    async with AsyncSessionLocal() as session:
        result = await get_embedding_for_image(
            session,
            image_id,
        )

        assert result is not None
        assert result.image_id == image_id
        assert result.model == "test-model"


@pytest.mark.asyncio
async def test_get_embedding_for_post_returns_matching_embedding():
    post_id = uuid4()

    async with AsyncSessionLocal() as session:
        post = Post(
            id=post_id,
            title="Test post",
            content="Test content",
        )

        session.add(post)
        await session.flush()

        embedding = Embedding(
            post_id=post_id,
            model="test-model",
            dimensions=3,
            vector=[0.3, 0.2, 0.1],
        )

        session.add(embedding)
        await session.commit()

    async with AsyncSessionLocal() as session:
        result = await get_embedding_for_post(
            session,
            post_id,
        )

        assert result is not None
        assert result.post_id == post_id
        assert result.model == "test-model"


@pytest.mark.asyncio
async def test_get_embedding_for_image_returns_none_when_missing():
    async with AsyncSessionLocal() as session:
        result = await get_embedding_for_image(
            session,
            uuid4(),
        )

        assert result is None


@pytest.mark.asyncio
async def test_list_image_embeddings_filters_by_model():
    image_id_one = uuid4()
    image_id_two = uuid4()

    async with AsyncSessionLocal() as session:
        image_one = Image(
            id=image_id_one,
            source_url="https://example.com/image-one.jpg",
            filename="image-one.jpg",
            mime_type="image/jpeg",
        )

        image_two = Image(
            id=image_id_two,
            source_url="https://example.com/image-two.jpg",
            filename="image-two.jpg",
            mime_type="image/jpeg",
        )

        session.add_all([image_one, image_two])
        await session.flush()

        embedding_one = Embedding(
            image_id=image_id_one,
            model="model-a",
            dimensions=3,
            vector=[0.1, 0.2, 0.3],
        )

        embedding_two = Embedding(
            image_id=image_id_two,
            model="model-b",
            dimensions=3,
            vector=[0.3, 0.2, 0.1],
        )

        session.add_all([embedding_one, embedding_two])
        await session.commit()

    async with AsyncSessionLocal() as session:
        results = await list_image_embeddings(
            session,
            model="model-a",
        )

        assert len(results) == 1
        assert results[0].image_id == image_id_one
        assert results[0].model == "model-a"


@pytest.mark.asyncio
async def test_list_image_embeddings_respects_limit():
    image_ids = [uuid4() for _ in range(3)]

    async with AsyncSessionLocal() as session:
        images = [
            Image(
                id=image_id,
                source_url=f"https://example.com/{image_id}.jpg",
                filename=f"{image_id}.jpg",
                mime_type="image/jpeg",
            )
            for image_id in image_ids
        ]

        session.add_all(images)
        await session.flush()

        embeddings = [
            Embedding(
                image_id=image_id,
                model="limit-test",
                dimensions=3,
                vector=[0.1, 0.2, 0.3],
            )
            for image_id in image_ids
        ]

        session.add_all(embeddings)
        await session.commit()

    async with AsyncSessionLocal() as session:
        results = await list_image_embeddings(
            session,
            model="limit-test",
            limit=2,
        )

        assert len(results) == 2

@pytest.mark.asyncio
async def test_create_image_embedding_persists_vector():
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        image = Image(
            id=image_id,
            source_url="https://example.com/vector-test.jpg",
            filename="vector-test.jpg",
            mime_type="image/jpeg",
        )

        session.add(image)
        await session.flush()

        embedding = await create_image_embedding(
            session,
            image_id=image_id,
            model="persistence-test-model",
            vector=[0.11, 0.22, 0.33],
        )

        await session.commit()

        assert embedding.image_id == image_id
        assert embedding.model == "persistence-test-model"
        assert embedding.dimensions == 3
        assert embedding.vector == [0.11, 0.22, 0.33]


@pytest.mark.asyncio
async def test_create_image_embedding_can_be_read_back():
    image_id = uuid4()

    async with AsyncSessionLocal() as session:
        image = Image(
            id=image_id,
            source_url="https://example.com/vector-readback.jpg",
            filename="vector-readback.jpg",
            mime_type="image/jpeg",
        )

        session.add(image)
        await session.flush()

        await create_image_embedding(
            session,
            image_id=image_id,
            model="readback-test-model",
            vector=[0.4, 0.5, 0.6],
        )

        await session.commit()

    async with AsyncSessionLocal() as session:
        result = await get_embedding_for_image(
            session,
            image_id,
        )

        assert result is not None
        assert result.image_id == image_id
        assert result.model == "readback-test-model"
        assert result.dimensions == 3
        assert result.vector == [0.4, 0.5, 0.6]



@pytest.mark.asyncio
async def test_search_similar_images_returns_nearest_vector_first():
    image_id_one = uuid4()
    image_id_two = uuid4()

    async with AsyncSessionLocal() as session:
        images = [
            Image(
                id=image_id_one,
                source_url="https://example.com/near.jpg",
                filename="near.jpg",
                mime_type="image/jpeg",
            ),
            Image(
                id=image_id_two,
                source_url="https://example.com/far.jpg",
                filename="far.jpg",
                mime_type="image/jpeg",
            ),
        ]

        session.add_all(images)
        await session.flush()

        await create_image_embedding(
            session,
            image_id=image_id_one,
            model="search-test-model",
            vector=[1.0, 0.0, 0.0],
        )

        await create_image_embedding(
            session,
            image_id=image_id_two,
            model="search-test-model",
            vector=[0.0, 1.0, 0.0],
        )

        await session.commit()

    async with AsyncSessionLocal() as session:
        results = await search_similar_images(
            session,
            query_vector=[0.9, 0.1, 0.0],
            model="search-test-model",
            limit=2,
        )

        assert len(results) == 2
        assert results[0].image_id == image_id_one
        assert results[1].image_id == image_id_two
import pytest
from uuid import uuid4

from app.db.session import AsyncSessionLocal
from app.models.post import Post
from app.repositories.embedding_repository import (
    create_post_embedding,
    get_embedding_for_post,
)


@pytest.mark.asyncio
async def test_create_and_get_post_embedding():
    post_id = uuid4()

    async with AsyncSessionLocal() as session:
        post = Post(
            id=post_id,
            title="Fox photography",
            content="A fox walking through a forest.",
        )

        session.add(post)
        await session.flush()

        embedding = await create_post_embedding(
            session,
            post_id=post_id,
            model="model-a",
            vector=[0.1, 0.2, 0.3],
        )

        await session.commit()

        assert embedding.post_id == post_id
        assert embedding.model == "model-a"
        assert embedding.dimensions == 3
        assert embedding.vector == [0.1, 0.2, 0.3]

    async with AsyncSessionLocal() as session:
        result = await get_embedding_for_post(
            session,
            post_id,
        )

        assert result is not None
        assert result.post_id == post_id
        assert result.model == "model-a"
        assert result.dimensions == 3
