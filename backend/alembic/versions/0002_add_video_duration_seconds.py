"""add video duration seconds

Revision ID: 0002_add_video_duration_seconds
Revises: 0001_initial_schema
Create Date: 2026-05-25 00:00:00
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "0002_add_video_duration_seconds"
down_revision: str | None = "0001_initial_schema"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("videos", sa.Column("duration_seconds", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("videos", "duration_seconds")
