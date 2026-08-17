import pytest

from app.application.get_analyst_forecast import GetAnalystForecast
from app.domain.entities import AnalystForecast


class FakeGateway:
    async def load_forecast(self, ticker: str) -> AnalystForecast:
        return AnalystForecast(
            ticker=ticker,
            current_price=100,
            target_low=90,
            target_mean=120,
            target_median=118,
            target_high=150,
            recommendation="buy",
            analyst_count=20,
            recommendations={"strongBuy": 4, "buy": 12, "hold": 4, "sell": 0, "strongSell": 0},
            ratings=[],
        )


@pytest.mark.asyncio
async def test_analyst_forecast_normalizes_ticker() -> None:
    result = await GetAnalystForecast(FakeGateway()).execute(" nvda ")
    assert result["ticker"] == "NVDA"
    assert result["targetMean"] == 120


@pytest.mark.asyncio
async def test_analyst_forecast_rejects_invalid_ticker() -> None:
    with pytest.raises(ValueError):
        await GetAnalystForecast(FakeGateway()).execute("")
