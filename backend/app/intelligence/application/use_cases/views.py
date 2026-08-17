import asyncio
from collections import Counter
from datetime import UTC, datetime, timedelta

from app.intelligence.application.ports import IntelligenceDataSource, SignalSnapshotRepository
from app.intelligence.application.use_cases.get_opportunities import GetOpportunities


class GetIntelligenceOverview:
    def __init__(self, opportunities: GetOpportunities) -> None:
        self.opportunities = opportunities

    async def execute(
        self,
        portfolio_tickers: list[str] | None = None,
        symbols: list[str] | None = None,  # backward compat, ignored
    ) -> dict:
        payload = await self.opportunities.execute(
            portfolio_tickers=portfolio_tickers,
            limit=100,
        )
        items = payload["opportunities"]
        trends = payload["trends"]
        stats = payload["pipelineStats"]
        distribution = Counter(item["exposure"]["level"] for item in items)
        return {
            "activeOpportunities": len(items),
            "activeTrends": len(trends),
            "highestIntelligenceScore": max(
                (item["intelligenceScore"]["total"] for item in items), default=None
            ),
            "lastUpdatedAt": payload["updatedAt"],
            "topOpportunities": items[:5],
            "topTrends": trends[:5],
            "beneficiaryDistribution": {
                "direct": distribution["direct"],
                "secondOrder": distribution["second_order"],
                "thirdOrder": distribution["third_order"],
            },
            # Discovery engine stats — shown on Overview page
            "companiesScanned": stats["universeSize"],
            "candidates": stats["candidateCount"],
            "deepAnalyses": stats["deepAnalysisCount"],
            "opportunities": stats["opportunityCount"],
            "newDiscoveries": stats["newDiscoveryCount"],
        }


class GetDiscoveryFeed:
    """
    Returns three buckets for the Discovery Feed UI:
      - top_opportunities:  highest intelligence score
      - new_discoveries:    isNewDiscovery = true, sorted by score
      - emerging:           scoreVelocity >= threshold, even if score is not top
    """

    def __init__(self, opportunities: GetOpportunities) -> None:
        self.opportunities = opportunities

    async def execute(
        self,
        portfolio_tickers: list[str] | None = None,
        velocity_threshold: float = 5.0,
        limit_per_bucket: int = 10,
    ) -> dict:
        payload = await self.opportunities.execute(
            portfolio_tickers=portfolio_tickers,
            limit=200,
        )
        all_items = payload["opportunities"]

        top = sorted(all_items, key=lambda x: x["intelligenceScore"]["total"], reverse=True)[:limit_per_bucket]
        new_discoveries = [item for item in all_items if item["isNewDiscovery"]]
        new_discoveries = sorted(new_discoveries, key=lambda x: x["intelligenceScore"]["total"], reverse=True)[:limit_per_bucket]
        emerging = [item for item in all_items if item["scoreVelocity"] >= velocity_threshold]
        emerging = sorted(emerging, key=lambda x: x["scoreVelocity"], reverse=True)[:limit_per_bucket]

        return {
            "topOpportunities": top,
            "newDiscoveries": new_discoveries,
            "emerging": emerging,
            "trends": payload["trends"],
            "pipelineStats": payload["pipelineStats"],
            "updatedAt": payload["updatedAt"],
        }


class GetPerformance:
    def __init__(self, snapshots: SignalSnapshotRepository, data_source: IntelligenceDataSource) -> None:
        self.snapshots = snapshots
        self.data_source = data_source

    def _get_benchmark_price_at(self, dt: datetime, spy_series) -> float | None:
        if not spy_series or not spy_series.points:
            return None
        target_ts = dt.timestamp()
        best_price = None
        for p in spy_series.points:
            if p.timestamp <= target_ts:
                best_price = p.close
            else:
                break
        return best_price or spy_series.points[0].close

    async def execute(self, ticker: str | None = None, limit: int = 200) -> dict:
        snapshots = await self.snapshots.list(ticker, limit)
        tickers = sorted({item["ticker"] for item in snapshots})
        
        prices_task = asyncio.gather(*(self.data_source.load_current_price(item) for item in tickers))
        spy_task = self.data_source.load_market_series("SPY", "5y")
        
        prices, spy_series = await asyncio.gather(prices_task, spy_task)
        current_prices = dict(zip(tickers, prices, strict=False))
        
        spy_current = spy_series.current_price if spy_series else None
        
        now = datetime.now(UTC)
        by_ticker = Counter(item["ticker"] for item in snapshots)
        history = []
        
        total_excess = 0.0
        total_return = 0.0
        completed_count = 0
        
        for item in snapshots:
            created_at = datetime.fromisoformat(item["createdAt"])
            current = current_prices.get(item["ticker"])
            signal_price = item["stockPrice"]
            old_enough = created_at <= now - timedelta(days=1)
            
            signal_return = None
            excess_return = None
            status = "Insufficient history"
            
            if old_enough and signal_price not in {None, 0} and current is not None:
                signal_return = round((current - signal_price) / signal_price * 100, 2)
                status = "Available"
                
                spy_signal_price = self._get_benchmark_price_at(created_at, spy_series)
                if spy_signal_price and spy_current:
                    spy_return = (spy_current - spy_signal_price) / spy_signal_price * 100
                    excess_return = round(signal_return - spy_return, 2)
                    
                    total_excess += excess_return
                    total_return += signal_return
                    completed_count += 1
            
            history.append({
                **item,
                "currentPrice": current,
                "returnSinceSignal": signal_return,
                "excessReturn": excess_return,
                "returnStatus": status
            })
            
        avg_score = round(sum(item["intelligenceScore"] for item in snapshots) / len(snapshots), 1) if snapshots else None
        avg_return = round(total_return / completed_count, 2) if completed_count else None
        avg_excess = round(total_excess / completed_count, 2) if completed_count else None
        
        return {
            "totalSnapshots": len(snapshots),
            "snapshotsByTicker": dict(by_ticker),
            "averageIntelligenceScore": avg_score,
            "averageReturn": avg_return,
            "averageExcessReturn": avg_excess,
            "signalHistory": history,
            "updatedAt": now.isoformat()
        }
