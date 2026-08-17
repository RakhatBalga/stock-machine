from functools import lru_cache

from app.application.get_analyst_forecast import GetAnalystForecast
from app.application.get_company_news import GetCompanyNews
from app.application.get_company_overview import GetCompanyOverview
from app.application.get_exchange_rates import GetExchangeRates
from app.application.get_market_data import GetMarketData
from app.application.search_companies import SearchCompanies
from app.infrastructure.config import get_settings
from app.infrastructure.fx.open_exchange_gateway import OpenExchangeRateGateway
from app.infrastructure.market.yahoo_analyst_gateway import YahooAnalystForecastGateway
from app.infrastructure.market.yahoo_market_gateway import YahooMarketDataGateway
from app.infrastructure.market.yahoo_search_gateway import YahooFinanceSearchGateway
from app.infrastructure.news.google_news_gateway import GoogleNewsGateway
from app.infrastructure.sec.edgar_gateway import SecEdgarGateway


@lru_cache
def get_company_overview_use_case() -> GetCompanyOverview:
    return GetCompanyOverview(SecEdgarGateway(get_settings().sec_user_agent))


@lru_cache
def get_company_news_use_case() -> GetCompanyNews:
    return GetCompanyNews(GoogleNewsGateway())


@lru_cache
def get_company_search_use_case() -> SearchCompanies:
    return SearchCompanies(YahooFinanceSearchGateway())


@lru_cache
def get_market_data_use_case() -> GetMarketData:
    return GetMarketData(YahooMarketDataGateway())


@lru_cache
def get_analyst_forecast_use_case() -> GetAnalystForecast:
    return GetAnalystForecast(YahooAnalystForecastGateway())


@lru_cache
def get_exchange_rates_use_case() -> GetExchangeRates:
    return GetExchangeRates(OpenExchangeRateGateway())
