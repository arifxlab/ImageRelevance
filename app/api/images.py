from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.repositories.image_repository import get_image, list_images
from app.schemas.image import ImageListResponse, ImageResponse

router = APIRouter(prefix="/images", tags=["images"])


async def get_session():
    async with AsyncSessionLocal() as session:
        yield session


@router.get(
    "",
    response_model=ImageListResponse,
)
async def list_image_endpoint(
    limit: int = Query(default=100, ge=1, le=100),
    session: AsyncSession = Depends(get_session),  # noqa: B008
) -> ImageListResponse:
    images = await list_images(
        session=session,
        limit=limit,
    )

    items = [
        ImageResponse.model_validate(image)
        for image in images
    ]

    return ImageListResponse(
        items=items,
        count=len(items),
    )


@router.get(
    "/{image_id}",
    response_model=ImageResponse,
)
async def get_image_endpoint(
    image_id: UUID,
    session: AsyncSession = Depends(get_session),  # noqa: B008
) -> ImageResponse:
    image = await get_image(
        session=session,
        image_id=image_id,
    )

    if image is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Image not found: {image_id}",
        )

    return ImageResponse.model_validate(image)
