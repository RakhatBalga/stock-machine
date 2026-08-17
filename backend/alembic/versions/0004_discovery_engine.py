"""Discovery engine columns — is_new_discovery, score_velocity, discovery_chain

Revision ID: 0004
Revises: 0003
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Add discovery-engine columns to intelligence_snapshots
    op.add_column(
        "intelligence_snapshots",
        sa.Column("is_new_discovery", sa.Boolean(), server_default="false", nullable=False),
    )
    op.add_column(
        "intelligence_snapshots",
        sa.Column("score_velocity", sa.Float(), server_default="0", nullable=False),
    )
    op.add_column(
        "intelligence_snapshots",
        sa.Column(
            "discovery_chain",
            sa.JSON().with_variant(postgresql.JSONB(), "postgresql"),
            nullable=True,
        ),
    )
    # Index for fast discovery-only queries
    op.create_index(
        "ix_intelligence_snapshots_is_new_discovery",
        "intelligence_snapshots",
        ["is_new_discovery"],
    )
    # Index for score velocity queries (emerging tab)
    op.create_index(
        "ix_intelligence_snapshots_score_velocity",
        "intelligence_snapshots",
        ["score_velocity"],
    )


def downgrade() -> None:
    op.drop_index("ix_intelligence_snapshots_score_velocity", table_name="intelligence_snapshots")
    op.drop_index("ix_intelligence_snapshots_is_new_discovery", table_name="intelligence_snapshots")
    op.drop_column("intelligence_snapshots", "discovery_chain")
    op.drop_column("intelligence_snapshots", "score_velocity")
    op.drop_column("intelligence_snapshots", "is_new_discovery")
