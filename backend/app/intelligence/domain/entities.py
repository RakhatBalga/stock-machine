"""
Domain entities for the Intelligence Market Discovery Engine.

Architecture:
  Market Universe → Cheap Screening → Trend Detection → Candidate Discovery
  → Beneficiary Mapping → Deep Analysis → Intelligence Score → Opportunities

Portfolio holdings are used ONLY as labels at output time.
They are NEVER used as input to the discovery pipeline.
"""
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from enum import StrEnum


class EvidenceKind(StrEnum):
    FACT = "fact"
    MODEL_INFERENCE = "model_inference"
    CALCULATED_METRIC = "calculated_metric"


class BeneficiaryLevel(StrEnum):
    DIRECT = "direct"
    SECOND_ORDER = "second_order"
    THIRD_ORDER = "third_order"


class PortfolioStatus(StrEnum):
    OWNED = "owned"
    WATCHLIST = "watchlist"
    NEW = "new"          # Never seen in portfolio or watchlist → NEW DISCOVERY


# ---------------------------------------------------------------------------
# Cheap Screening
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ScreeningResult:
    """
    Lightweight quantitative metrics for a single company.
    Computed without LLM from market data only.
    Used to rank the full universe and select a candidate subset.
    """
    ticker: str
    momentum_1m: float | None        # 1-month price return %
    momentum_3m: float | None        # 3-month price return %
    momentum_6m: float | None        # 6-month price return %
    relative_strength: float | None  # vs sector ETF
    revenue_growth: float | None     # YoY %
    revenue_acceleration: float | None  # Δ in revenue growth (pp)
    eps_surprise: float | None       # latest earnings surprise %
    unusual_volume: float | None     # volume / 90-day average
    insider_net: float | None        # (buys - sells) / (buys + sells)
    market_cap_tier: str = "mid"

    @property
    def composite_screen_score(self) -> float:
        """Fast composite score for ranking without LLM."""
        score = 50.0
        weights = [
            (self.momentum_3m, 0.25),
            (self.relative_strength, 0.20),
            (self.revenue_growth, 0.20),
            (self.revenue_acceleration, 0.15),
            (self.eps_surprise, 0.10),
            (self.insider_net, 0.10),
        ]
        total_weight = 0.0
        for value, weight in weights:
            if value is not None:
                # Normalize: value of +20% → adds +10 to score
                score += min(max(value * 0.5, -25), 25) * weight
                total_weight += weight
        if total_weight > 0:
            # Re-center if only partial data is available
            score = 50 + (score - 50) / max(total_weight, 0.5)
        return round(max(0.0, min(100.0, score)), 1)


# ---------------------------------------------------------------------------
# Discovery Chain — explains the path from trend to company
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class DiscoveryStep:
    label: str       # e.g. "AI Infrastructure" | "Electrical Infrastructure" | "Transformers"
    kind: str        # "trend" | "industry" | "product" | "company"


@dataclass(frozen=True)
class DiscoveryChain:
    """
    The chain that led Intelligence to discover this company.
    e.g.  AI → Advanced Packaging → Semiconductor Equipment → AMAT

    Enables the UI to show:
      "Why did FinScope find this company?"
    """
    steps: tuple[DiscoveryStep, ...]
    relation_type: str     # "supply_chain" | "demand_beneficiary" | "infrastructure"
    order: BeneficiaryLevel

    def to_dict(self) -> dict:
        return {
            "steps": [{"label": s.label, "kind": s.kind} for s in self.steps],
            "relationType": self.relation_type,
            "order": self.order.value,
        }


# ---------------------------------------------------------------------------
# Evidence
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Evidence:
    label: str
    value: str
    kind: EvidenceKind
    source_url: str | None = None
    document_id: str | None = None

    def to_dict(self) -> dict:
        result = asdict(self)
        result["kind"] = self.kind.value
        result["sourceUrl"] = result.pop("source_url")
        result["documentId"] = result.pop("document_id")
        return result


# ---------------------------------------------------------------------------
# Fundamental Analysis
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class FundamentalAcceleration:
    revenue_growth: list[float]
    revenue_acceleration: float
    net_income_direction: str
    cash_direction: str
    signal: str

    def to_dict(self) -> dict:
        return {
            "revenueGrowth": self.revenue_growth,
            "revenueAcceleration": self.revenue_acceleration,
            "netIncomeDirection": self.net_income_direction,
            "cashDirection": self.cash_direction,
            "signal": self.signal,
        }


@dataclass(frozen=True)
class SecReportComparison:
    latest_period: str | None
    previous_period: str | None
    revenue_change: float | None
    net_income_change: float | None
    assets_change: float | None
    cash_change: float | None
    operating_cash_flow_change: float | None
    guidance_change: str
    demand_signal: str
    capex_direction: str
    backlog_direction: str
    margin_signal: str
    management_tone: str
    filing_url: str | None

    def to_dict(self) -> dict:
        return {
            "latestPeriod": self.latest_period,
            "previousPeriod": self.previous_period,
            "revenueChange": self.revenue_change,
            "netIncomeChange": self.net_income_change,
            "assetsChange": self.assets_change,
            "cashChange": self.cash_change,
            "operatingCashFlowChange": self.operating_cash_flow_change,
            "guidanceChange": self.guidance_change,
            "demandSignal": self.demand_signal,
            "capexDirection": self.capex_direction,
            "backlogDirection": self.backlog_direction,
            "marginSignal": self.margin_signal,
            "managementTone": self.management_tone,
            "filingUrl": self.filing_url,
        }


# ---------------------------------------------------------------------------
# Trends
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Trend:
    id: str
    name: str
    description: str
    category: str
    score: float
    confidence: float
    velocity: float
    first_detected: date
    company_count: int
    factors: list[str]
    score_history: list[dict]
    # Breadth fields — must come from multiple independent companies/sources
    industries_affected: int = 0
    independent_sources: int = 0
    sec_confirmations: int = 0
    supporting_news: tuple[dict, ...] = ()
    related_companies: tuple[str, ...] = ()
    updated_at: datetime | None = None
    crowding_score: float = 0.0
    lifecycle_state: str = "Emerging"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "score": self.score,
            "confidence": self.confidence,
            "velocity": self.velocity,
            "firstDetected": self.first_detected.isoformat(),
            "companyCount": self.company_count,
            "industriesAffected": self.industries_affected,
            "independentSources": self.independent_sources,
            "secConfirmations": self.sec_confirmations,
            "factors": self.factors,
            "scoreHistory": self.score_history,
            "supportingNews": list(self.supporting_news),
            "relatedCompanies": list(self.related_companies),
            "crowdingScore": self.crowding_score,
            "lifecycleState": self.lifecycle_state,
            "detectedAt": self.first_detected.isoformat(),
            "updatedAt": (
                self.updated_at or datetime.combine(self.first_detected, datetime.min.time())
            ).isoformat(),
        }


@dataclass(frozen=True)
class CompanyTrendExposure:
    trend_id: str
    level: BeneficiaryLevel
    score: float
    explanation: str
    evidence_quote: str | None = None

    def to_dict(self) -> dict:
        return {
            "trendId": self.trend_id,
            "level": self.level.value,
            "score": self.score,
            "explanation": self.explanation,
            "evidenceQuote": self.evidence_quote,
        }


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class IntelligenceScore:
    total: float
    discovery: float
    investment: float
    components: dict[str, float]
    weights: dict[str, float | dict[str, float]]

    def to_dict(self) -> dict:
        return {
            "total": self.total,
            "discovery": self.discovery,
            "investment": self.investment,
            "components": self.components,
            "weights": self.weights
        }


# ---------------------------------------------------------------------------
# Analyst Forecasts
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BankForecast:
    institution: str
    rating: str
    target_price: float | None
    previous_target: float | None
    upside: float | None
    published_at: datetime
    source_url: str | None
    analyst_name: str | None = None
    action: str | None = None  # raised, lowered, maintained

    def to_dict(self) -> dict:
        return {
            "institution": self.institution,
            "rating": self.rating,
            "targetPrice": self.target_price,
            "previousTarget": self.previous_target,
            "upside": self.upside,
            "publishedAt": self.published_at.isoformat(),
            "sourceUrl": self.source_url,
            "analystName": self.analyst_name,
            "action": self.action,
        }

@dataclass(frozen=True)
class AnalystConsensus:
    ticker: str
    rating: str | None
    mean_target: float | None
    high_target: float | None
    low_target: float | None
    analyst_count: int | None
    updated_at: datetime

    def to_dict(self) -> dict:
        return {
            "ticker": self.ticker,
            "rating": self.rating,
            "meanTarget": self.mean_target,
            "highTarget": self.high_target,
            "lowTarget": self.low_target,
            "analystCount": self.analyst_count,
            "updatedAt": self.updated_at.isoformat(),
        }


# ---------------------------------------------------------------------------
# Opportunity — the main output entity
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Opportunity:
    ticker: str
    company: str
    sector: str
    trend: Trend
    exposure: CompanyTrendExposure
    intelligence_score: IntelligenceScore
    confidence: float
    why_now: list[str]
    catalysts: list[str]
    risks: list[str]
    evidence: list[Evidence]
    acceleration: FundamentalAcceleration
    sec_comparison: SecReportComparison
    current_price: float | None
    # Discovery metadata
    is_new_discovery: bool = False
    portfolio_status: PortfolioStatus = PortfolioStatus.NEW
    discovery_chain: DiscoveryChain | None = None
    score_velocity: float = 0.0        # change in score vs 7 days ago
    
    # Market Cap and Analyst Data
    market_cap: float | None = None
    market_cap_category: str | None = None
    analyst_consensus: AnalystConsensus | None = None
    bank_forecasts: list[BankForecast] = field(default_factory=list)

    # Optional extras
    management_commentary: dict | None = None
    management_change_score: float = 50.0
    updated_at: datetime | None = None
    source_errors: tuple[str, ...] = ()

    def to_dict(self) -> dict:
        return {
            "ticker": self.ticker,
            "company": self.company,
            "sector": self.sector,
            "trend": self.trend.to_dict(),
            "exposure": self.exposure.to_dict(),
            "intelligenceScore": self.intelligence_score.to_dict(),
            "confidence": self.confidence,
            "whyNow": self.why_now,
            "catalysts": self.catalysts,
            "risks": self.risks,
            "evidence": [item.to_dict() for item in self.evidence],
            "acceleration": self.acceleration.to_dict(),
            "secComparison": self.sec_comparison.to_dict(),
            "currentPrice": self.current_price,
            "isNewDiscovery": self.is_new_discovery,
            "portfolioStatus": self.portfolio_status.value,
            "discoveryChain": self.discovery_chain.to_dict() if self.discovery_chain else None,
            "scoreVelocity": self.score_velocity,
            "marketCap": self.market_cap,
            "marketCapCategory": self.market_cap_category,
            "analystConsensus": self.analyst_consensus.to_dict() if self.analyst_consensus else None,
            "bankForecasts": [bf.to_dict() for bf in self.bank_forecasts],
            "managementCommentary": self.management_commentary,
            "managementChangeScore": self.management_change_score,
            "updatedAt": self.updated_at.isoformat() if self.updated_at else None,
            "sourceErrors": list(self.source_errors),
        }


# ---------------------------------------------------------------------------
# Signal Snapshot — stored in PostgreSQL for historical tracking
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SignalSnapshot:
    ticker: str
    captured_at: datetime
    score: float
    components: dict[str, float]
    trend_id: str
    share_price: float | None
    thesis: str
    confidence: float
    evidence: list[dict]
    beneficiary_level: str = "third_order"
    trend_score: float = 0
    why_now: tuple[str, ...] = ()
    catalysts: tuple[str, ...] = ()
    risks: tuple[str, ...] = ()
    is_new_discovery: bool = False
    discovery_chain: dict | None = None
    score_velocity: float = 0.0
    analysis_run_id: str | None = None
    algorithm_version: str = "intelligence-v2-discovery"
    
    # Analyst metrics
    analyst_consensus_target: float | None = None
    analyst_consensus_rating: str | None = None
    analyst_expected_upside: float | None = None
    analyst_count: int | None = None
