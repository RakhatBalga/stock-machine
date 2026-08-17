import asyncio
from datetime import UTC, datetime

from app.infrastructure.market.yahoo_market_gateway import YahooMarketDataGateway
from app.infrastructure.news.google_news_gateway import GoogleNewsGateway
from app.infrastructure.sec.edgar_gateway import SecEdgarGateway
from app.intelligence.application.ports import ResearchCompany
from app.intelligence.domain.universe import COMPANY_UNIVERSE, get_universe_companies


class FinScopeResearchDataSource:
    def __init__(self, sec_user_agent: str) -> None:
        self.sec = SecEdgarGateway(sec_user_agent)
        self.news = GoogleNewsGateway()
        self.market = YahooMarketDataGateway()

    async def load_company(self, ticker: str) -> ResearchCompany:
        # Look up from universe; fallback to dynamically fetched profile
        universe = COMPANY_UNIVERSE.get(ticker.upper())
        if not universe:
            profile = await self.market.load_profile(ticker)
            return ResearchCompany(
                ticker=ticker.upper(),
                name=profile.get("name") or ticker.upper(),
                sector=profile.get("sector") or "Unknown",
                industry=profile.get("industry") or "Unknown",
                quarters=[],
                annuals=[],
                transactions=[],
                filings=[],
                news=[],
                current_price=None,
                momentum=None,
                source_errors=("not_in_universe",),
            )

        overview, news, market = await asyncio.gather(
            self.sec.load_company_overview(ticker),
            self.news.load_news(ticker),
            self.market.load_market_series(ticker, "3mo"),
            return_exceptions=True,
        )
        errors = []
        if isinstance(overview, Exception):
            errors.append("sec")
            overview = None
        if isinstance(news, Exception):
            errors.append("news")
            news = []
        if isinstance(market, Exception):
            errors.append("market")
            market = None

        filings = overview.filings if overview else []
        filing_texts = await self.sec.load_filing_texts(filings) if filings else []
        momentum = None
        if market and market.points and market.points[0].close:
            momentum = round(
                (market.current_price - market.points[0].close) / market.points[0].close * 100, 1
            )
        return ResearchCompany(
            ticker=ticker.upper(),
            name=overview.name if overview else universe.name,
            sector=universe.sector,
            industry=universe.industry,
            quarters=overview.quarters if overview else [],
            annuals=overview.financials if overview else [],
            transactions=[trade.to_dict() for trade in overview.transactions] if overview else [],
            filings=filings,
            news=[item.to_dict() for item in news[:12]],
            current_price=market.current_price if market else None,
            momentum=momentum,
            cik=overview.cik if overview else universe.cik,
            exchange=overview.exchange if overview else universe.exchange,
            filing_texts=tuple(filing_texts),
            source_errors=tuple(errors),
            updated_at=overview.updated_at if overview else datetime.now(UTC),
        )

    async def load_current_price(self, ticker: str) -> float | None:
        try:
            return (await self.market.load_market_series(ticker, "1mo")).current_price
        except (ValueError, OSError):
            return None

    async def load_market_series(self, ticker: str, period: str):
        try:
            return await self.market.load_market_series(ticker, period)
        except (ValueError, OSError):
            return None
