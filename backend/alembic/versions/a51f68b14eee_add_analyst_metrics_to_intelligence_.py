"""add analyst metrics to intelligence_snapshots

Revision ID: a51f68b14eee
Revises: 94c2d48114f8
Create Date: 2026-08-17 15:33:03.102093

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a51f68b14eee'
down_revision: Union[str, None] = '94c2d48114f8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('intelligence_snapshots', sa.Column('analyst_consensus_target', sa.Float(), nullable=True))
    op.add_column('intelligence_snapshots', sa.Column('analyst_consensus_rating', sa.String(length=32), nullable=True))
    op.add_column('intelligence_snapshots', sa.Column('analyst_expected_upside', sa.Float(), nullable=True))
    op.add_column('intelligence_snapshots', sa.Column('analyst_count', sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column('intelligence_snapshots', 'analyst_count')
    op.drop_column('intelligence_snapshots', 'analyst_expected_upside')
    op.drop_column('intelligence_snapshots', 'analyst_consensus_rating')
    op.drop_column('intelligence_snapshots', 'analyst_consensus_target')
