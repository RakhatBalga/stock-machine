from typing import Protocol

from app.domain.entities import AnalystForecast, CompanyOverview, CompanySearchResult, MarketSeries, NewsItem


class CompanyDataGateway(Protocol):
    async def load_company_overview(self, ticker: str) -> CompanyOverview: ...


class CompanyNewsGateway(Protocol):
    async def load_news(self, ticker: str) -> list[NewsItem]: ...


class CompanySearchGateway(Protocol):
    async def search_companies(self, query: str) -> list[CompanySearchResult]: ...


class MarketDataGateway(Protocol):
    async def load_market_series(self, ticker: str, period: str) -> MarketSeries: ...


class AnalystForecastGateway(Protocol):
    async def load_forecast(self, ticker: str) -> AnalystForecast: ...


class ExchangeRateGateway(Protocol):
    async def load_usd_rates(self, currencies: set[str]) -> tuple[dict[str, float], str]: ...
