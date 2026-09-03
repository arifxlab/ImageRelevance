from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.main import app
from app.models.image import Image
from app.models.post import Post
from app.models.review import Review
from app.models.suggestion import Suggestion


async def create_test_suggestion(
    session,
    status: str = "pending",
):
    post_id = uuid4()
    image_id = uuid4()

    session.add(
        Post(
            id=post_id,
            title="Review API Test",
            content="Testing review API.",
        )
    )

    session.add(
        Image(
            id=image_id,
            source_url="https://example.com/review-api.jpg",
            filename="review-api.jpg",
            mime_type="image/jpeg",
        )
    )

    await session.flush()

    suggestion = Suggestion(
        post_id=post_id,
        image_id=image_id,
        similarity=0.95,
        decision="accepted",
        explanation="Strong match.",
        status=status,
    )

    session.add(suggestion)
    await session.commit()
    await session.refresh(suggestion)

    return suggestion


@pytest.mark.asyncio
async def test_review_api_approves_pending_suggestion():
    async with AsyncSessionLocal() as session:
        suggestion = await create_test_suggestion(session)
        suggestion_id = suggestion.id

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/suggestions/{suggestion_id}/review",
            json={
                "decision": "approved",
                "reason": "Human reviewer confirmed relevance.",
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["suggestion_id"] == str(suggestion_id)
    assert data["status"] == "approved"
    assert data["decision"] == "approved"
    assert data["reason"] == (
        "Human reviewer confirmed relevance."
    )
    assert data["review_id"]


@pytest.mark.asyncio
async def test_review_api_rejects_pending_suggestion():
    async with AsyncSessionLocal() as session:
        suggestion = await create_test_suggestion(session)
        suggestion_id = suggestion.id

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/suggestions/{suggestion_id}/review",
            json={
                "decision": "rejected",
                "reason": "Image is not suitable.",
            },
        )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "rejected"
    assert data["decision"] == "rejected"
    assert data["reason"] == "Image is not suitable."


@pytest.mark.asyncio
async def test_review_api_returns_404_for_missing_suggestion():
    suggestion_id = uuid4()

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/suggestions/{suggestion_id}/review",
            json={
                "decision": "approved",
            },
        )

    assert response.status_code == 404
    assert "Suggestion not found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_review_api_returns_409_for_invalid_transition():
    async with AsyncSessionLocal() as session:
        suggestion = await create_test_suggestion(
            session,
            status="approved",
        )
        suggestion_id = suggestion.id

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/suggestions/{suggestion_id}/review",
            json={
                "decision": "rejected",
                "reason": "Invalid second decision.",
            },
        )

    assert response.status_code == 409
    assert "Invalid suggestion state transition" in (
        response.json()["detail"]
    )


@pytest.mark.asyncio
async def test_review_api_validates_decision():
    suggestion_id = uuid4()

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/suggestions/{suggestion_id}/review",
            json={
                "decision": "maybe",
            },
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_review_api_persists_audit_record():
    async with AsyncSessionLocal() as session:
        suggestion = await create_test_suggestion(session)
        suggestion_id = suggestion.id

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            f"/suggestions/{suggestion_id}/review",
            json={
                "decision": "approved",
                "reason": "Audit trail verification.",
            },
        )

    assert response.status_code == 200

    review_id = response.json()["review_id"]

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Review).where(
                Review.id == review_id,
            )
        )

        review = result.scalar_one()

        assert review.suggestion_id == suggestion_id
        assert review.decision == "approved"
        assert review.reason == "Audit trail verification."
