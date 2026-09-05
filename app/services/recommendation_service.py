from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.mismatch_guard import evaluate_candidate
from app.repositories.embedding_repository import (
    get_embedding_for_post,
    search_similar_images_with_scores,
)
from app.repositories.image_metadata_repository import get_image_metadata
from app.repositories.suggestion_repository import create_suggestion
from app.schemas.vision import VisionAnalysis


async def generate_recommendations(
    session: AsyncSession,
    post_id: UUID,
    expected_subject: str,
    expected_category: str,
    model: str,
    limit: int = 10,
) -> list:
    """Generate ranked image recommendations for a post."""

    post_embedding = await get_embedding_for_post(
        session,
        post_id,
    )

    if post_embedding is None:
        raise ValueError(
            f"Post embedding not found: {post_id}"
        )

    candidates = await search_similar_images_with_scores(
        session,
        query_vector=post_embedding.vector,
        model=model,
        limit=limit,
    )

    suggestions = []

    try:
        for image_embedding, similarity in candidates:
            if image_embedding.image_id is None:
                continue

            metadata = await get_image_metadata(
                session,
                image_embedding.image_id,
            )

            if metadata is None:
                continue

            attributes = [
                item.strip()
                for item in metadata.attributes.split(",")
                if item.strip()
            ]

            analysis = VisionAnalysis(
                subject=metadata.subject,
                category=metadata.category,
                attributes=attributes,
                caption=metadata.caption,
                confidence=metadata.confidence,
                tags=[],
            )

            guard_result = evaluate_candidate(
                similarity=similarity,
                image_analysis=analysis,
                expected_subject=expected_subject,
                expected_category=expected_category,
            )

            suggestion = await create_suggestion(
                session,
                post_id=post_id,
                image_id=image_embedding.image_id,
                similarity=similarity,
                decision=(
                    "accepted"
                    if guard_result.accepted
                    else "rejected"
                ),
                explanation=guard_result.reason,
            )

            suggestions.append(suggestion)

        await session.commit()

    except Exception:
        await session.rollback()
        raise

    return suggestions
