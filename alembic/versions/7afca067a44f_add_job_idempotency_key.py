"""add job idempotency key

Revision ID: 7afca067a44f
Revises: baad9987045e
Create Date: 2026-08-24 15:03:21.643635

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "7afca067a44f"
down_revision: Union[str, Sequence[str], None] = "baad9987045e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.add_column(
        "processing_jobs",
        sa.Column(
            "idempotency_key",
            sa.String(length=255),
            nullable=True,
        ),
    )

    op.execute(
        sa.text(
            """
            UPDATE processing_jobs
            SET idempotency_key = 'legacy-' || id::text
            WHERE idempotency_key IS NULL
            """
        )
    )

    op.alter_column(
        "processing_jobs",
        "idempotency_key",
        existing_type=sa.String(length=255),
        nullable=False,
    )

    op.create_unique_constraint(
        "uq_processing_jobs_idempotency_key",
        "processing_jobs",
        ["idempotency_key"],
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_constraint(
        "uq_processing_jobs_idempotency_key",
        "processing_jobs",
        type_="unique",
    )

    op.drop_column(
        "processing_jobs",
        "idempotency_key",
    )
