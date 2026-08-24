import pytest
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError

from app.db.session import AsyncSessionLocal
from app.models.job import ProcessingJob


@pytest.mark.asyncio
async def test_different_idempotency_keys_are_allowed():
    first_key = "idempotency-test-001"
    second_key = "idempotency-test-002"

    async with AsyncSessionLocal() as session:
        session.add_all(
            [
                ProcessingJob(idempotency_key=first_key),
                ProcessingJob(idempotency_key=second_key),
            ]
        )
        await session.commit()

        result = await session.execute(
            delete(ProcessingJob).where(
                ProcessingJob.idempotency_key.in_(
                    [first_key, second_key]
                )
            )
        )
        await session.commit()

        assert result.rowcount == 2


@pytest.mark.asyncio
async def test_duplicate_idempotency_key_is_rejected():
    key = "idempotency-test-duplicate"

    async with AsyncSessionLocal() as session:
        session.add(ProcessingJob(idempotency_key=key))
        await session.commit()

    async with AsyncSessionLocal() as session:
        session.add(ProcessingJob(idempotency_key=key))

        with pytest.raises(IntegrityError):
            await session.commit()

        await session.rollback()

        await session.execute(
            delete(ProcessingJob).where(
                ProcessingJob.idempotency_key == key
            )
        )
        await session.commit()
