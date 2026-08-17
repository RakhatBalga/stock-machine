"""complete Intelligence bounded-context persistence

Revision ID: 0003
Revises: 0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.rename_table("intelligence_signal_snapshots", "intelligence_snapshots")
    op.drop_constraint(
        "intelligence_signal_snapshots_ticker_trend_id_signal_date_key",
        "intelligence_snapshots",
        type_="unique",
    )
    op.alter_column("intelligence_snapshots", "score", new_column_name="intelligence_score")
    op.alter_column("intelligence_snapshots", "share_price", new_column_name="stock_price")
    op.execute(
        "ALTER TABLE intelligence_snapshots ALTER COLUMN component_scores "
        "TYPE JSONB USING component_scores::jsonb"
    )
    op.execute(
        "ALTER TABLE intelligence_snapshots ALTER COLUMN evidence "
        "TYPE JSONB USING evidence::jsonb"
    )
    op.add_column("intelligence_snapshots", sa.Column("trend_score", sa.Float(), nullable=False, server_default="0"))
    op.add_column("intelligence_snapshots", sa.Column("beneficiary_level", sa.String(32), nullable=False, server_default="third_order"))
    op.add_column("intelligence_snapshots", sa.Column("why_now", postgresql.JSONB(), nullable=False, server_default="[]"))
    op.add_column("intelligence_snapshots", sa.Column("catalysts", postgresql.JSONB(), nullable=False, server_default="[]"))
    op.add_column("intelligence_snapshots", sa.Column("risks", postgresql.JSONB(), nullable=False, server_default="[]"))
    op.add_column("intelligence_snapshots", sa.Column("algorithm_version", sa.String(64), nullable=False, server_default="intelligence-v1"))
    op.drop_column("intelligence_snapshots", "signal_date")
    op.drop_column("intelligence_snapshots", "thesis")
    op.create_table(
        "intelligence_trends",
        sa.Column("id", sa.String(120), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("slug", sa.String(120), nullable=False, unique=True),
        sa.Column("category", sa.String(120), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("velocity", sa.Float(), nullable=False),
        sa.Column("supporting_news", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("detected_at", sa.Date(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "company_trend_relations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ticker", sa.String(12), nullable=False),
        sa.Column("trend_id", sa.String(120), sa.ForeignKey("intelligence_trends.id", ondelete="CASCADE"), nullable=False),
        sa.Column("beneficiary_level", sa.String(32), nullable=False),
        sa.Column("exposure_score", sa.Float(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("evidence", postgresql.JSONB(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("ticker", "trend_id"),
    )
    op.create_index("ix_company_trend_relations_ticker", "company_trend_relations", ["ticker"])
    op.create_index("ix_company_trend_relations_trend_id", "company_trend_relations", ["trend_id"])


def downgrade() -> None:
    op.drop_table("company_trend_relations")
    op.drop_table("intelligence_trends")
    op.add_column("intelligence_snapshots", sa.Column("signal_date", sa.Date(), nullable=True))
    op.add_column("intelligence_snapshots", sa.Column("thesis", sa.Text(), nullable=True))
    for column in ("algorithm_version", "risks", "catalysts", "why_now", "beneficiary_level", "trend_score"):
        op.drop_column("intelligence_snapshots", column)
    op.alter_column("intelligence_snapshots", "stock_price", new_column_name="share_price")
    op.alter_column("intelligence_snapshots", "intelligence_score", new_column_name="score")
    op.rename_table("intelligence_snapshots", "intelligence_signal_snapshots")
