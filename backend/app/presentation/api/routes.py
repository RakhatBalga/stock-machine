from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.application.get_analyst_forecast import GetAnalystForecast
from app.application.get_company_news import GetCompanyNews
from app.application.get_company_overview import GetCompanyOverview
from app.application.get_exchange_rates import GetExchangeRates
from app.application.get_market_data import GetMarketData
from app.application.search_companies import SearchCompanies
from app.presentation.api.auth import require_user
from app.presentation.api.dependencies import (
    get_analyst_forecast_use_case,
    get_company_news_use_case,
    get_company_overview_use_case,
    get_company_search_use_case,
    get_exchange_rates_use_case,
    get_market_data_use_case,
)

router = APIRouter(prefix="/api/v1")

@router.get("/health")
async def health() -> dict: return {"status": "ok"}

@router.get("/me")
async def me(claims: Annotated[dict, Depends(require_user)]) -> dict:
    return {"subject": claims.get("sub"), "email": claims.get("email")}


@router.get("/companies/search")
async def search_companies(q: str, use_case: Annotated[SearchCompanies, Depends(get_company_search_use_case)]) -> dict:
    try:
        return {"items": await use_case.execute(q), "provider": "Yahoo Finance"}
    except Exception as error:
        raise HTTPException(status_code=502, detail="Company search is temporarily unavailable") from error


@router.get("/market-data")
async def market_data(
    symbols: str,
    period: str,
    use_case: Annotated[GetMarketData, Depends(get_market_data_use_case)],
) -> dict:
    try:
        return await use_case.execute(symbols.split(","), period)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=502, detail="Market data is temporarily unavailable") from error


@router.get("/companies/{ticker}/analyst-forecast")
async def analyst_forecast(
    ticker: str,
    use_case: Annotated[GetAnalystForecast, Depends(get_analyst_forecast_use_case)],
) -> dict:
    try:
        return await use_case.execute(ticker)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=502, detail="Analyst forecasts are temporarily unavailable") from error

@router.get("/companies/{ticker}")
async def company_overview(ticker: str, use_case: Annotated[GetCompanyOverview, Depends(get_company_overview_use_case)]) -> dict:
    try:
        return (await use_case.execute(ticker)).to_dict()
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=502, detail="SEC EDGAR is temporarily unavailable") from error


@router.get("/companies/{ticker}/news")
async def company_news(ticker: str, use_case: Annotated[GetCompanyNews, Depends(get_company_news_use_case)]) -> dict:
    try:
        return {"ticker": ticker.upper(), "items": await use_case.execute(ticker)}
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=502, detail="News feed is temporarily unavailable") from error


@router.get("/fx")
async def exchange_rates(use_case: Annotated[GetExchangeRates, Depends(get_exchange_rates_use_case)]) -> dict:
    try:
        return await use_case.execute()
    except Exception as error:
        raise HTTPException(status_code=502, detail="Exchange rates are temporarily unavailable") from error
