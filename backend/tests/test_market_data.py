from app.application.get_market_data import GetMarketData
from app.domain.entities import MarketPricePoint, MarketSeries


class FakeMarketGateway:
    async def load_market_series(self, ticker: str, period: str) -> MarketSeries:
        return MarketSeries(
            ticker=ticker,
            name=ticker,
            currency="USD",
            current_price=100.0,
            previous_close=98.0,
            market_time=1,
            points=[MarketPricePoint(timestamp=1, close=100.0)],
        )


async def test_market_data_normalizes_and_deduplicates_symbols() -> None:
    result = await GetMarketData(FakeMarketGateway()).execute([" mu ", "MU", "nbis"], "1y")
    assert [item["ticker"] for item in result["items"]] == ["MU", "NBIS"]


async def test_market_data_rejects_unknown_period() -> None:
    try:
        await GetMarketData(FakeMarketGateway()).execute(["MU"], "10y")
    except ValueError as error:
        assert "Unsupported" in str(error)
    else:
        raise AssertionError("Invalid periods must be rejected")
