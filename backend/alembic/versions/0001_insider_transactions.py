"""initial insider transactions"""
from alembic import op
import sqlalchemy as sa
revision = "0001"; down_revision = None; branch_labels = None; depends_on = None

def upgrade():
    op.create_table("insider_transactions", sa.Column("id",sa.Integer(),primary_key=True), sa.Column("ticker",sa.String(12),nullable=False), sa.Column("owner",sa.String(255),nullable=False), sa.Column("title",sa.String(255),nullable=False), sa.Column("trade_date",sa.Date(),nullable=False), sa.Column("trade_type",sa.String(8),nullable=False), sa.Column("shares",sa.Float(),nullable=False), sa.Column("price",sa.Float()), sa.Column("filing_url",sa.String(600),nullable=False), sa.Column("created_at",sa.DateTime(timezone=True),server_default=sa.func.now()), sa.UniqueConstraint("filing_url","owner","trade_date","shares"))
    op.create_index("ix_insider_transactions_ticker","insider_transactions",["ticker"])

def downgrade(): op.drop_table("insider_transactions")
