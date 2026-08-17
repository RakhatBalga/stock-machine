from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.persistence.models import (
    CompanyTrendRelationRecord,
    IntelligenceSignalSnapshotRecord,
    IntelligenceTrendRecord,
)
from app.intelligence.domain.entities import SignalSnapshot


class SqlAlchemySignalSnapshotRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save(self, snapshot: SignalSnapshot) -> bool:
        try:
            self.session.add(
                IntelligenceSignalSnapshotRecord(
                    ticker=snapshot.ticker,
                    created_at=snapshot.captured_at,
                    intelligence_score=snapshot.score,
                    component_scores=snapshot.components,
                    trend_id=snapshot.trend_id,
                    trend_score=snapshot.trend_score,
                    stock_price=snapshot.share_price,
                    confidence=snapshot.confidence,
                    beneficiary_level=snapshot.beneficiary_level,
                    why_now=list(snapshot.why_now),
                    catalysts=list(snapshot.catalysts),
                    risks=list(snapshot.risks),
                    evidence=snapshot.evidence,
                    algorithm_version=snapshot.algorithm_version,
                    is_new_discovery=snapshot.is_new_discovery,
                    discovery_chain=snapshot.discovery_chain,
                    score_velocity=snapshot.score_velocity,
                    analysis_run_id=snapshot.analysis_run_id,
                    analyst_consensus_target=snapshot.analyst_consensus_target,
                    analyst_consensus_rating=snapshot.analyst_consensus_rating,
                    analyst_expected_upside=snapshot.analyst_expected_upside,
                    analyst_count=snapshot.analyst_count,
                )
            )
            await self.session.commit()
            return True
        except (SQLAlchemyError, OSError):
            await self.session.rollback()
            return False

    async def save_research_graph(self, trends: list, opportunities: list[dict]) -> None:
        try:
            for trend in trends:
                record = await self.session.get(IntelligenceTrendRecord, trend.id)
                values = {
                    "name": trend.name,
                    "slug": trend.id,
                    "category": trend.category,
                    "description": trend.description,
                    "score": trend.score,
                    "confidence": trend.confidence,
                    "velocity": trend.velocity,
                    "supporting_news": list(trend.supporting_news),
                    "detected_at": trend.first_detected,
                    "updated_at": trend.updated_at,
                }
                if record:
                    for key, value in values.items():
                        setattr(record, key, value)
                else:
                    self.session.add(IntelligenceTrendRecord(id=trend.id, **values))
            await self.session.flush()
            for opportunity in opportunities:
                ticker = opportunity["ticker"]
                trend_id = opportunity["trend"]["id"]
                relation = await self.session.scalar(
                    select(CompanyTrendRelationRecord).where(
                        CompanyTrendRelationRecord.ticker == ticker,
                        CompanyTrendRelationRecord.trend_id == trend_id,
                    )
                )
                values = {
                    "beneficiary_level": opportunity["exposure"]["level"],
                    "exposure_score": opportunity["exposure"]["score"],
                    "confidence": opportunity["confidence"],
                    "evidence": opportunity["evidence"],
                }
                if relation:
                    for key, value in values.items():
                        setattr(relation, key, value)
                else:
                    self.session.add(CompanyTrendRelationRecord(ticker=ticker, trend_id=trend_id, **values))
            await self.session.commit()
        except (SQLAlchemyError, OSError):
            await self.session.rollback()

    async def list(self, ticker: str | None = None, limit: int = 200) -> list[dict]:
        statement = select(IntelligenceSignalSnapshotRecord).order_by(
            IntelligenceSignalSnapshotRecord.created_at.desc()
        ).limit(limit)
        if ticker:
            statement = statement.where(IntelligenceSignalSnapshotRecord.ticker == ticker.upper())
        records = (await self.session.scalars(statement)).all()
        return [
            {
                "id": item.id,
                "ticker": item.ticker,
                "createdAt": item.created_at.isoformat(),
                "stockPrice": item.stock_price,
                "intelligenceScore": item.intelligence_score,
                "componentScores": item.component_scores,
                "trendId": item.trend_id,
                "trendScore": item.trend_score,
                "confidence": item.confidence,
                "beneficiaryLevel": item.beneficiary_level,
                "whyNow": item.why_now,
                "catalysts": item.catalysts,
                "risks": item.risks,
                "algorithmVersion": item.algorithm_version,
                "isNewDiscovery": getattr(item, "is_new_discovery", False),
                "scoreVelocity": getattr(item, "score_velocity", 0.0),
                "analysisRunId": getattr(item, "analysis_run_id", None),
            }
            for item in records
        ]

    async def get_recent_score(
        self, ticker: str, trend_id: str, days_ago: int = 7
    ) -> float | None:
        """Return the intelligence score from ~N days ago for velocity calculation."""
        try:
            cutoff = datetime.now(UTC) - timedelta(days=days_ago + 1)
            statement = (
                select(IntelligenceSignalSnapshotRecord)
                .where(
                    IntelligenceSignalSnapshotRecord.ticker == ticker.upper(),
                    IntelligenceSignalSnapshotRecord.trend_id == trend_id,
                    IntelligenceSignalSnapshotRecord.created_at <= datetime.now(UTC) - timedelta(days=days_ago - 1),
                    IntelligenceSignalSnapshotRecord.created_at >= cutoff,
                )
                .order_by(IntelligenceSignalSnapshotRecord.created_at.desc())
                .limit(1)
            )
            record = await self.session.scalar(statement)
            return record.intelligence_score if record else None
        except (SQLAlchemyError, OSError):
            return None
