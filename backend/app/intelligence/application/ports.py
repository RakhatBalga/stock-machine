from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from typing import Protocol

from app.intelligence.domain.entities import (
    AnalystConsensus,
    BankForecast,
    FundamentalAcceleration,
    IntelligenceScore,
    PortfolioStatus,
    ScreeningResult,
    SignalSnapshot,
    Trend,
)


@dataclass(frozen=True)
class ResearchCompany:
    ticker: str
    name: str
    sector: str
    industry: str
    quarters: list[dict]
    annuals: list[dict]
    transactions: list[dict]
    filings: list[dict]
    news: list[dict]
    current_price: float | None
    momentum: float | None
    cik: str = ""
    exchange: str = ""
    filing_texts: tuple[dict, ...] = ()
    source_errors: tuple[str, ...] = ()
    updated_at: datetime = field(default_factory=lambda: datetime.min.replace(tzinfo=UTC))

    @property
    def texts(self) -> list[str]:
        return [
            self.sector,
            self.industry,
            *(item.get("title", "") for item in self.news),
            *(item.get("text", "") for item in self.filing_texts),
        ]

    @property
    def source_dates(self) -> list[date]:
        values = []
        for item in self.news:
            raw = item.get("publishedAt")
            if raw:
                try:
                    values.append(date.fromisoformat(raw[:10]))
                except ValueError:
                    pass
        return values

    @property
    def has_filing_text(self) -> bool:
        return bool(self.filing_texts)

    @property
    def shares_outstanding(self) -> float | None:
        if not self.annuals:
            return None
        return self.annuals[-1].get("sharesOutstanding")

    @property
    def market_cap(self) -> float | None:
        shares = self.shares_outstanding
        if not shares or not self.current_price:
            return None
        return shares * self.current_price

    @property
    def pe_ratio(self) -> float | None:
        mc = self.market_cap
        if not mc or not self.annuals:
            return None
        net_income = self.annuals[-1].get("netIncome")
        if not net_income or net_income <= 0:
            return None
        return mc / net_income

    @property
    def ps_ratio(self) -> float | None:
        mc = self.market_cap
        if not mc or not self.annuals:
            return None
        revenue = self.annuals[-1].get("revenue")
        if not revenue or revenue <= 0:
            return None
        return mc / revenue


class IntelligenceDataSource(Protocol):
    async def load_company(self, ticker: str) -> ResearchCompany: ...

    async def load_current_price(self, ticker: str) -> float | None: ...


class IntelligenceScoringService(Protocol):
    def calculate(self, components: dict[str, float]) -> IntelligenceScore: ...

class AnalystForecastDataSource(Protocol):
    async def load_forecasts(self, ticker: str) -> tuple[AnalystConsensus | None, list[BankForecast]]: ...


class MarketScreeningSource(Protocol):
    """
    Provides cheap quantitative data for the full universe.
    No SEC / LLM calls — only market prices and basic fundamentals.
    """
    async def load_screening_batch(
        self,
        tickers: list[str],
    ) -> list[ScreeningResult]: ...


class SignalSnapshotRepository(Protocol):
    async def save(self, snapshot: SignalSnapshot) -> bool: ...

    async def save_research_graph(self, trends: list, opportunities: list[dict]) -> None: ...

    async def list(self, ticker: str | None = None, limit: int = 200) -> list[dict]: ...

    async def get_recent_score(self, ticker: str, trend_id: str, days_ago: int = 7) -> float | None: ...
