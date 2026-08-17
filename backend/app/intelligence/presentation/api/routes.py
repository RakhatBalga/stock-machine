from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.config import get_settings
from app.infrastructure.persistence.database import get_session
from app.intelligence.application.use_cases.get_opportunities import GetOpportunities, GetTrends
from app.intelligence.application.use_cases.views import (
    GetDiscoveryFeed,
    GetIntelligenceOverview,
    GetPerformance,
)
from app.intelligence.domain.universe import UNIVERSE_SIZE, is_in_universe
from app.intelligence.infrastructure.data_sources.finscope import FinScopeResearchDataSource
from app.intelligence.infrastructure.repositories.snapshots import SqlAlchemySignalSnapshotRepository

router = APIRouter(prefix="/api/v1/intelligence", tags=["intelligence"])


from app.infrastructure.ai.gemini_provider import GeminiProvider
from app.infrastructure.ai.openai_provider import OpenAIProvider
from app.infrastructure.ai.mock_provider import MockProvider
from app.infrastructure.cache.redis_llm_cache import RedisLLMCache
from app.intelligence.infrastructure.data_sources.yahoo_analyst import YahooAnalystForecastProvider

def _services(session: AsyncSession):
    settings = get_settings()
    source = FinScopeResearchDataSource(settings.sec_user_agent)
    snapshots = SqlAlchemySignalSnapshotRepository(session)
    
    llm_provider = None
    if settings.intelligence_llm_provider == "gemini" and settings.gemini_api_key:
        llm_provider = GeminiProvider(settings.gemini_api_key)
    elif settings.intelligence_llm_provider == "openai" and settings.openai_api_key:
        llm_provider = OpenAIProvider(settings.openai_api_key)
    elif settings.intelligence_llm_provider == "mock":
        llm_provider = MockProvider()
        
    llm_cache = RedisLLMCache(settings.redis_url) if settings.redis_url else None
    
    analyst_source = YahooAnalystForecastProvider()
    
    opportunities = GetOpportunities(source, snapshots, llm_provider, llm_cache, analyst_source)
    return source, snapshots, opportunities


def _parse_portfolio(portfolio_tickers: str | None) -> list[str]:
    if not portfolio_tickers:
        return []
    return [t.strip().upper() for t in portfolio_tickers.split(",") if t.strip()]


@router.get("/trends")
async def trends(
    portfolio_tickers: str | None = None,  # optional, for labelling only
) -> dict:
    try:
        use_case = GetTrends(FinScopeResearchDataSource(get_settings().sec_user_agent))
        return await use_case.execute()
    except Exception as error:
        raise HTTPException(status_code=502, detail="Intelligence sources are temporarily unavailable") from error


@router.get("/trends/{trend_id}")
async def trend_detail(trend_id: str) -> dict:
    payload = await trends()
    match = next((item for item in payload["items"] if item["id"] == trend_id), None)
    if not match:
        raise HTTPException(status_code=404, detail="Trend is not active")
    return match


@router.get("/opportunities")
async def opportunities(
    session: Annotated[AsyncSession, Depends(get_session)],
    portfolio_tickers: str | None = None,         # comma-separated, labelling only
    minimum_score: float = Query(0, ge=0, le=100),
    sector: str | None = None,
    trend: str | None = None,
    beneficiary_level: str | None = Query(None, pattern="^(direct|second_order|third_order)$"),
    search: str | None = Query(None, max_length=80),
    discovery_only: bool = False,
    score_velocity_min: float | None = Query(None, ge=0),
    market_cap_tier: str | None = Query(None, pattern="^(small|mid|large)$"),
    offset: int = Query(0, ge=0),
    limit: int = Query(25, ge=1, le=100),
    candidate_limit: int = Query(80, ge=10, le=350),
    deep_analysis_limit: int = Query(20, ge=5, le=80),
) -> dict:
    try:
        _, _, use_case = _services(session)
        return await use_case.execute(
            portfolio_tickers=_parse_portfolio(portfolio_tickers),
            minimum_score=minimum_score,
            sector=sector,
            trend_id=trend,
            beneficiary_level=beneficiary_level,
            search=search,
            discovery_only=discovery_only,
            score_velocity_min=score_velocity_min,
            market_cap_tier=market_cap_tier,
            offset=offset,
            limit=limit,
            candidate_limit=candidate_limit,
            deep_analysis_limit=deep_analysis_limit,
        )
    except Exception as error:
        raise HTTPException(status_code=502, detail="Intelligence engine is temporarily unavailable") from error


@router.get("/opportunities/{ticker}")
async def opportunity(ticker: str, session: Annotated[AsyncSession, Depends(get_session)]) -> dict:
    ticker = ticker.upper().strip()
    if not is_in_universe(ticker):
        raise HTTPException(status_code=404, detail=f"{ticker} is not in the Intelligence Universe")
    try:
        _, _, use_case = _services(session)
        payload = await use_case.execute(
            deep_analysis_limit=1,
            candidate_limit=10,
            limit=20,
        )
        # Filter to requested ticker
        match = next((o for o in payload["opportunities"] if o["ticker"] == ticker), None)
        if not match:
            raise HTTPException(status_code=404, detail="No active opportunity for ticker")
        return match
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=502, detail="Intelligence engine is temporarily unavailable") from error


@router.post("/analyze/{ticker}")
async def analyze(ticker: str, session: Annotated[AsyncSession, Depends(get_session)]) -> dict:
    return await opportunity(ticker, session)


@router.get("/overview")
async def overview(
    session: Annotated[AsyncSession, Depends(get_session)],
    portfolio_tickers: str | None = None,
) -> dict:
    try:
        _, _, opportunities_use_case = _services(session)
        return await GetIntelligenceOverview(opportunities_use_case).execute(
            portfolio_tickers=_parse_portfolio(portfolio_tickers)
        )
    except Exception as error:
        raise HTTPException(status_code=502, detail="Intelligence overview is temporarily unavailable") from error


@router.get("/discovery-feed")
async def discovery_feed(
    session: Annotated[AsyncSession, Depends(get_session)],
    portfolio_tickers: str | None = None,
    velocity_threshold: float = Query(5.0, ge=0),
    limit_per_bucket: int = Query(10, ge=1, le=50),
) -> dict:
    """
    Returns three discovery buckets:
      - topOpportunities: highest intelligence score
      - newDiscoveries:   isNewDiscovery = true
      - emerging:         scoreVelocity >= velocity_threshold
    """
    try:
        _, _, opportunities_use_case = _services(session)
        return await GetDiscoveryFeed(opportunities_use_case).execute(
            portfolio_tickers=_parse_portfolio(portfolio_tickers),
            velocity_threshold=velocity_threshold,
            limit_per_bucket=limit_per_bucket,
        )
    except Exception as error:
        raise HTTPException(status_code=502, detail="Discovery feed is temporarily unavailable") from error


@router.get("/universe")
async def universe_info() -> dict:
    """Returns metadata about the current Intelligence Universe."""
    from app.intelligence.domain.universe import COMPANY_UNIVERSE, SCREENING_CONFIG
    by_sector: dict[str, int] = {}
    for c in COMPANY_UNIVERSE.values():
        by_sector[c.sector] = by_sector.get(c.sector, 0) + 1
    return {
        "totalCompanies": UNIVERSE_SIZE,
        "screeningConfig": SCREENING_CONFIG,
        "bySector": by_sector,
        "source": "IntelligenceUniverse v2 — independent of user portfolio",
    }


@router.get("/snapshots")
async def snapshots(
    session: Annotated[AsyncSession, Depends(get_session)],
    ticker: str | None = None,
    discovery_only: bool = False,
    limit: int = Query(200, ge=1, le=1000),
) -> dict:
    try:
        repository = SqlAlchemySignalSnapshotRepository(session)
        items = await repository.list(ticker, limit)
        if discovery_only:
            items = [item for item in items if item.get("isNewDiscovery")]
        return {"items": items}
    except Exception as error:
        raise HTTPException(status_code=503, detail="Snapshot storage is unavailable") from error


@router.get("/performance")
async def performance(
    session: Annotated[AsyncSession, Depends(get_session)],
    ticker: str | None = None,
    limit: int = Query(200, ge=1, le=1000),
) -> dict:
    source, repository, _ = _services(session)
    return await GetPerformance(repository, source).execute(ticker, limit)
