"""intelligence signal snapshots

Revision ID: 0002
Revises: 0001
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "intelligence_signal_snapshots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ticker", sa.String(length=12), nullable=False),
        sa.Column("signal_date", sa.Date(), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("component_scores", sa.JSON(), nullable=False),
        sa.Column("trend_id", sa.String(length=120), nullable=False),
        sa.Column("share_price", sa.Float(), nullable=True),
        sa.Column("thesis", sa.Text(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("evidence", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("ticker", "trend_id", "signal_date"),
    )
    op.create_index("ix_intelligence_signal_snapshots_ticker", "intelligence_signal_snapshots", ["ticker"])
    op.create_index("ix_intelligence_signal_snapshots_signal_date", "intelligence_signal_snapshots", ["signal_date"])
    op.create_index("ix_intelligence_signal_snapshots_trend_id", "intelligence_signal_snapshots", ["trend_id"])


def downgrade() -> None:
    op.drop_index("ix_intelligence_signal_snapshots_trend_id", table_name="intelligence_signal_snapshots")
    op.drop_index("ix_intelligence_signal_snapshots_signal_date", table_name="intelligence_signal_snapshots")
    op.drop_index("ix_intelligence_signal_snapshots_ticker", table_name="intelligence_signal_snapshots")
    op.drop_table("intelligence_signal_snapshots")
