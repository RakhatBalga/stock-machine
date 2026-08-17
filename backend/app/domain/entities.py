from dataclasses import asdict, dataclass
from datetime import date, datetime
from enum import StrEnum


class TradeType(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


class Signal(StrEnum):
    ROUTINE_SALE = "ROUTINE SALE"
    PRE_PLANNED = "PRE-PLANNED"
    CLUSTER_SELLING = "CLUSTER SELLING"
    CONFIDENCE = "CONFIDENCE SIGNAL"


class NewsSentiment(StrEnum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


@dataclass(frozen=True)
class InsiderTrade:
    owner: str
    title: str
    date: date
    type: TradeType
    shares: float
    price: float | None
    value: float | None
    position_share: float | None
    planned: bool
    filing_url: str
    signal: Signal | None = None

    def to_dict(self) -> dict:
        result = asdict(self)
        result["date"] = self.date.isoformat()
        result["type"] = self.type.value
        result["signal"] = self.signal.value if self.signal else None
        result["positionShare"] = result.pop("position_share")
        result["filingUrl"] = result.pop("filing_url")
        return result


@dataclass(frozen=True)
class CompanyOverview:
    ticker: str
    cik: str
    name: str
    exchange: str
    industry: str
    updated_at: datetime
    transactions: list[InsiderTrade]
    financials: list[dict]
    quarters: list[dict]
    filings: list[dict]

    def to_dict(self) -> dict:
        return {
            "ticker": self.ticker, "cik": self.cik, "name": self.name,
            "exchange": self.exchange, "industry": self.industry,
            "updatedAt": self.updated_at.isoformat(), "source": "live",
            "transactions": [trade.to_dict() for trade in self.transactions],
            "financials": self.financials, "quarters": self.quarters,
            "filings": self.filings,
        }


@dataclass(frozen=True)
class NewsItem:
    title: str
    source: str
    published_at: datetime
    url: str
    sentiment: NewsSentiment = NewsSentiment.NEUTRAL

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "source": self.source,
            "publishedAt": self.published_at.isoformat(),
            "url": self.url,
            "sentiment": self.sentiment.value,
        }


@dataclass(frozen=True)
class CompanySearchResult:
    ticker: str
    name: str
    exchange: str
    industry: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class MarketPricePoint:
    timestamp: int
    close: float


@dataclass(frozen=True)
class MarketSeries:
    ticker: str
    name: str
    currency: str
    current_price: float
    previous_close: float | None
    market_time: int
    points: list[MarketPricePoint]

    def to_dict(self) -> dict:
        return {
            "ticker": self.ticker,
            "name": self.name,
            "currency": self.currency,
            "currentPrice": self.current_price,
            "previousClose": self.previous_close,
            "marketTime": self.market_time,
            "points": [asdict(point) for point in self.points],
        }


@dataclass(frozen=True)
class AnalystRating:
    firm: str
    date: datetime
    rating: str
    previous_rating: str | None
    action: str
    target: float | None
    previous_target: float | None

    def to_dict(self) -> dict:
        return {
            "firm": self.firm,
            "date": self.date.isoformat(),
            "rating": self.rating,
            "previousRating": self.previous_rating,
            "action": self.action,
            "target": self.target,
            "previousTarget": self.previous_target,
        }


@dataclass(frozen=True)
class AnalystForecast:
    ticker: str
    current_price: float | None
    target_low: float | None
    target_mean: float | None
    target_median: float | None
    target_high: float | None
    recommendation: str | None
    analyst_count: int | None
    recommendations: dict[str, int]
    ratings: list[AnalystRating]

    def to_dict(self) -> dict:
        return {
            "ticker": self.ticker,
            "currentPrice": self.current_price,
            "targetLow": self.target_low,
            "targetMean": self.target_mean,
            "targetMedian": self.target_median,
            "targetHigh": self.target_high,
            "recommendation": self.recommendation,
            "analystCount": self.analyst_count,
            "recommendations": self.recommendations,
            "ratings": [rating.to_dict() for rating in self.ratings],
            "provider": "Yahoo Finance",
        }
