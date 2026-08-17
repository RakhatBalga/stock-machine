from datetime import date, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase): pass


json_document = JSON().with_variant(JSONB(), "postgresql")

class InsiderTransactionRecord(Base):
    __tablename__ = "insider_transactions"
    __table_args__ = (UniqueConstraint("filing_url", "owner", "trade_date", "shares"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    owner: Mapped[str] = mapped_column(String(255))
    title: Mapped[str] = mapped_column(String(255))
    trade_date: Mapped[date] = mapped_column(Date)
    trade_type: Mapped[str] = mapped_column(String(8))
    shares: Mapped[float] = mapped_column(Float)
    price: Mapped[float | None] = mapped_column(Float)
    filing_url: Mapped[str] = mapped_column(String(600))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class IntelligenceSignalSnapshotRecord(Base):
    __tablename__ = "intelligence_snapshots"
    __table_args__ = (UniqueConstraint("ticker", "trend_id", "analysis_run_id", name="uq_snapshot_ticker_trend_run"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    stock_price: Mapped[float | None] = mapped_column(Float)
    intelligence_score: Mapped[float] = mapped_column(Float)
    component_scores: Mapped[dict] = mapped_column(json_document)
    trend_id: Mapped[str] = mapped_column(String(120), index=True)
    trend_score: Mapped[float] = mapped_column(Float)
    confidence: Mapped[float] = mapped_column(Float)
    beneficiary_level: Mapped[str] = mapped_column(String(32))
    why_now: Mapped[list] = mapped_column(json_document)
    catalysts: Mapped[list] = mapped_column(json_document)
    risks: Mapped[list] = mapped_column(json_document)
    evidence: Mapped[list] = mapped_column(json_document)
    algorithm_version: Mapped[str] = mapped_column(String(64))
    is_new_discovery: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    score_velocity: Mapped[float] = mapped_column(Float, default=0.0, server_default="0")
    discovery_chain: Mapped[dict | None] = mapped_column(json_document, nullable=True)
    
    # Analyst metrics
    analyst_consensus_target: Mapped[float | None] = mapped_column(Float, nullable=True)
    analyst_consensus_rating: Mapped[str | None] = mapped_column(String(32), nullable=True)
    analyst_expected_upside: Mapped[float | None] = mapped_column(Float, nullable=True)
    analyst_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    analysis_run_id: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class IntelligenceTrendRecord(Base):
    __tablename__ = "intelligence_trends"
    id: Mapped[str] = mapped_column(String(120), primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    slug: Mapped[str] = mapped_column(String(120), unique=True)
    category: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    score: Mapped[float] = mapped_column(Float)
    confidence: Mapped[float] = mapped_column(Float)
    velocity: Mapped[float] = mapped_column(Float)
    supporting_news: Mapped[list] = mapped_column(json_document)
    detected_at: Mapped[date] = mapped_column(Date)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class CompanyTrendRelationRecord(Base):
    __tablename__ = "company_trend_relations"
    __table_args__ = (UniqueConstraint("ticker", "trend_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(12), index=True)
    trend_id: Mapped[str] = mapped_column(ForeignKey("intelligence_trends.id", ondelete="CASCADE"), index=True)
    beneficiary_level: Mapped[str] = mapped_column(String(32))
    exposure_score: Mapped[float] = mapped_column(Float)
    confidence: Mapped[float] = mapped_column(Float)
    evidence: Mapped[list] = mapped_column(json_document)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
