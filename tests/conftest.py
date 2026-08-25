import os

import pytest_asyncio
from sqlalchemy import text

os.environ["DATABASE_URL"] = (
    "postgresql+asyncpg://postgres:postgres"
    "@localhost:5432/image_relevance_test"
)


@pytest_asyncio.fixture(autouse=True)
async def clean_database():
    from app.db.session import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        await session.execute(
            text(
                """
                TRUNCATE TABLE
                    reviews,
                    image_tags,
                    suggestions,
                    embeddings,
                    image_metadata,
                    posts,
                    images,
                    ai_call_records,
                    processing_jobs
                RESTART IDENTITY CASCADE
                """
            )
        )
        await session.commit()

    yield

    async with AsyncSessionLocal() as session:
        await session.execute(
            text(
                """
                TRUNCATE TABLE
                    reviews,
                    image_tags,
                    suggestions,
                    embeddings,
                    image_metadata,
                    posts,
                    images,
                    ai_call_records,
                    processing_jobs
                RESTART IDENTITY CASCADE
                """
            )
        )
        await session.commit()
