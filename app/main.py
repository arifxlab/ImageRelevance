from fastapi import FastAPI
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.api.images import router as images_router
from app.api.jobs import router as jobs_router
from app.api.posts import router as posts_router
from app.api.recommendations import router as recommendations_router
from app.api.reviews import router as reviews_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    debug=settings.debug,
)

engine = create_async_engine(settings.database_url)
redis_client = Redis.from_url(settings.redis_url)

app.include_router(jobs_router)
app.include_router(images_router)
app.include_router(posts_router)
app.include_router(recommendations_router)
app.include_router(reviews_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {
        "status": "ok",
        "service": settings.app_name,
    }


@app.get("/ready")
async def readiness() -> dict[str, str]:
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))

    await redis_client.ping()

    return {
        "status": "ready",
        "postgres": "ok",
        "redis": "ok",
    }
