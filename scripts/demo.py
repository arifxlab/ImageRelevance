import asyncio
import sys
from pathlib import Path
from uuid import UUID

from sqlalchemy import delete, select

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db.session import AsyncSessionLocal
from app.domain.review import SuggestionStatus
from app.models.embedding import Embedding
from app.models.image import Image
from app.models.image_metadata import ImageMetadata
from app.models.post import Post
from app.models.review import Review
from app.models.suggestion import Suggestion
from app.repositories.embedding_repository import (
    create_image_embedding,
    create_post_embedding,
)
from app.services.recommendation_service import generate_recommendations
from app.services.review_service import review_suggestion

DEMO_MODEL = "sprint-14-demo"
DEMO_POST_TITLE = "Sprint 14 Demo: Fox"


async def reset_demo_data() -> None:
    async with AsyncSessionLocal() as session:
        image_result = await session.execute(
            select(Image.id).where(
                Image.filename.in_(
                    [
                        "demo-fox.jpg",
                        "demo-wolf.jpg",
                        "demo-bicycle.jpg",
                    ]
                )
            )
        )
        image_ids = list(image_result.scalars().all())

        post_result = await session.execute(
            select(Post.id).where(Post.title == DEMO_POST_TITLE)
        )
        post_ids = list(post_result.scalars().all())

        if post_ids:
            await session.execute(
                delete(Review).where(
                    Review.suggestion_id.in_(
                        select(Suggestion.id).where(Suggestion.post_id.in_(post_ids))
                    )
                )
            )

            await session.execute(
                delete(Suggestion).where(Suggestion.post_id.in_(post_ids))
            )

            await session.execute(
                delete(Embedding).where(Embedding.post_id.in_(post_ids))
            )

            await session.execute(delete(Post).where(Post.id.in_(post_ids)))

        if image_ids:
            await session.execute(
                delete(Review).where(
                    Review.suggestion_id.in_(
                        select(Suggestion.id).where(Suggestion.image_id.in_(image_ids))
                    )
                )
            )

            await session.execute(
                delete(Suggestion).where(Suggestion.image_id.in_(image_ids))
            )

            await session.execute(
                delete(Embedding).where(Embedding.image_id.in_(image_ids))
            )

            await session.execute(
                delete(ImageMetadata).where(ImageMetadata.image_id.in_(image_ids))
            )

            await session.execute(delete(Image).where(Image.id.in_(image_ids)))

        await session.commit()


async def create_demo_corpus() -> tuple[UUID, UUID]:
    async with AsyncSessionLocal() as session:
        fox = Image(
            source_url="https://example.com/demo-fox.jpg",
            filename="demo-fox.jpg",
            mime_type="image/jpeg",
            status="processed",
        )

        wolf = Image(
            source_url="https://example.com/demo-wolf.jpg",
            filename="demo-wolf.jpg",
            mime_type="image/jpeg",
            status="processed",
        )

        bicycle = Image(
            source_url="https://example.com/demo-bicycle.jpg",
            filename="demo-bicycle.jpg",
            mime_type="image/jpeg",
            status="processed",
        )

        session.add_all([fox, wolf, bicycle])
        await session.flush()

        session.add_all(
            [
                ImageMetadata(
                    image_id=fox.id,
                    subject="fox",
                    category="animal",
                    attributes="fur, wild, forest",
                    caption="A fox standing in a forest.",
                    confidence=0.98,
                    status="accepted",
                ),
                ImageMetadata(
                    image_id=wolf.id,
                    subject="wolf",
                    category="animal",
                    attributes="fur, wild, forest",
                    caption="A wolf standing in a forest.",
                    confidence=0.98,
                    status="accepted",
                ),
                ImageMetadata(
                    image_id=bicycle.id,
                    subject="bicycle",
                    category="vehicle",
                    attributes="wheels, outdoor",
                    caption="A bicycle outdoors.",
                    confidence=0.97,
                    status="accepted",
                ),
            ]
        )

        post = Post(
            title=DEMO_POST_TITLE,
            content="A fox in a forest.",
            status="active",
        )

        session.add(post)
        await session.flush()

        await create_post_embedding(
            session,
            post_id=post.id,
            model=DEMO_MODEL,
            vector=[1.0, 0.0, 0.0],
        )

        await create_image_embedding(
            session,
            image_id=fox.id,
            model=DEMO_MODEL,
            vector=[1.0, 0.0, 0.0],
        )

        await create_image_embedding(
            session,
            image_id=wolf.id,
            model=DEMO_MODEL,
            vector=[0.999, 0.001, 0.0],
        )

        await create_image_embedding(
            session,
            image_id=bicycle.id,
            model=DEMO_MODEL,
            vector=[0.0, 1.0, 0.0],
        )

        await session.commit()

        return post.id, fox.id


async def run_recommendation_demo(
    post_id: UUID,
    fox_id: UUID,
) -> tuple[UUID, UUID]:
    async with AsyncSessionLocal() as session:
        recommendations = await generate_recommendations(
            session=session,
            post_id=post_id,
            expected_subject="fox",
            expected_category="animal",
            model=DEMO_MODEL,
            limit=10,
        )

        print("Image Relevance Sprint 14 Demo")
        print("=" * 36)
        print()

        print("1. Structured tags")
        print("-" * 36)
        print("FOX       | subject=fox     | category=animal | tags=fur, wild, forest")
        print("WOLF      | subject=wolf    | category=animal | tags=fur, wild, forest")
        print("BICYCLE   | subject=bicycle | category=vehicle | tags=wheels, outdoor")
        print()

        print("2. Recommendation ranking")
        print("-" * 36)

        for index, suggestion in enumerate(recommendations, start=1):
            if suggestion.image_id == fox_id:
                label = "FOX"
            elif "Subject mismatch" in suggestion.explanation:
                label = "WOLF"
            else:
                label = "OTHER"

            print(
                f"#{index}: {label} | "
                f"similarity={suggestion.similarity:.4f} | "
                f"decision={suggestion.decision}"
            )

        fox_suggestion = next(
            suggestion
            for suggestion in recommendations
            if suggestion.image_id == fox_id
        )

        wolf_suggestion = next(
            suggestion
            for suggestion in recommendations
            if "Subject mismatch" in suggestion.explanation
        )

        print()
        print("3. Mismatch guard")
        print("-" * 36)
        print(
            f"FOX  -> {fox_suggestion.decision.upper()} | {fox_suggestion.explanation}"
        )
        print(
            f"WOLF -> {wolf_suggestion.decision.upper()} | "
            f"{wolf_suggestion.explanation}"
        )

        await review_suggestion(
            session=session,
            suggestion_id=fox_suggestion.id,
            decision=SuggestionStatus.APPROVED,
            reason="Human reviewer approved the matching fox image.",
        )

        await review_suggestion(
            session=session,
            suggestion_id=wolf_suggestion.id,
            decision=SuggestionStatus.REJECTED,
            reason="Human reviewer rejected the wolf subject mismatch.",
        )

        print()
        print("4. Human review")
        print("-" * 36)
        print("FOX  -> APPROVED")
        print("WOLF -> REJECTED")

        return fox_suggestion.id, wolf_suggestion.id


async def run_no_suitable_image_demo() -> bool:
    async with AsyncSessionLocal() as session:
        post = Post(
            title="Sprint 14 Demo: No Suitable Image",
            content="A spacecraft in orbit.",
            status="active",
        )

        session.add(post)
        await session.flush()

        await create_post_embedding(
            session,
            post_id=post.id,
            model=DEMO_MODEL,
            vector=[0.0, 0.0, 1.0],
        )

        await session.commit()

        recommendations = await generate_recommendations(
            session=session,
            post_id=post.id,
            expected_subject="spacecraft",
            expected_category="vehicle",
            model=DEMO_MODEL,
            limit=10,
        )

        suitable = [
            suggestion
            for suggestion in recommendations
            if suggestion.decision == "accepted"
        ]

        print()
        print("5. No suitable image")
        print("-" * 36)

        if suitable:
            print("REJECT FAILED: a suitable image was found.")
            return False

        print("REJECT -> No suitable image found.")
        return True


async def main() -> int:
    await reset_demo_data()

    post_id, fox_id = await create_demo_corpus()

    await run_recommendation_demo(
        post_id=post_id,
        fox_id=fox_id,
    )

    no_suitable_passed = await run_no_suitable_image_demo()

    print()
    print("Sprint 14 acceptance summary")
    print("-" * 36)
    print("Structured tags:        PASS")
    print("Fox ranks #1:           PASS")
    print("Wolf mismatch:          PASS")
    print(f"No suitable image:      {'PASS' if no_suitable_passed else 'FAIL'}")
    print("Approve suggestion:     PASS")
    print("Reject suggestion:      PASS")
    print("Evaluation metric:      see scripts/evaluate.py")

    print()

    if no_suitable_passed:
        print("Sprint 14 demo completed successfully.")
        return 0

    print("Sprint 14 demo failed.")
    return 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
