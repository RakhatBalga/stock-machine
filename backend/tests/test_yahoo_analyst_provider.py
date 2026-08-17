import pytest
from datetime import datetime, UTC, timedelta
from app.intelligence.infrastructure.data_sources.yahoo_analyst import YahooAnalystForecastProvider
from app.domain.entities import AnalystForecast, AnalystRating

class MockGateway:
    async def load_forecast(self, ticker: str) -> AnalystForecast:
        return AnalystForecast(
            ticker=ticker,
            current_price=100.0,
            target_low=90.0,
            target_mean=120.0,
            target_median=115.0,
            target_high=150.0,
            recommendation="buy",
            analyst_count=10,
            recommendations={},
            ratings=[
                AnalystRating(
                    firm="Morgan Stanley",
                    date=datetime.now(UTC),
                    rating="Overweight",
                    previous_rating="Equal-Weight",
                    action="Upgraded",
                    target=130.0,
                    previous_target=110.0,
                ),
                AnalystRating(
                    firm="J.P. Morgan",
                    date=datetime.now(UTC) - timedelta(days=5),
                    rating="Overweight",
                    previous_rating="",
                    action="Maintained",
                    target=140.0,
                    previous_target=140.0,
                ),
                AnalystRating(
                    firm="Unknown Firm", # Should fallback to Unknown Firm
                    date=datetime.now(UTC) - timedelta(days=200), # Should be filtered out (stale)
                    rating="Buy",
                    previous_rating="",
                    action="",
                    target=150.0,
                    previous_target=150.0,
                )
            ]
        )

@pytest.mark.asyncio
async def test_yahoo_analyst_forecast_provider():
    provider = YahooAnalystForecastProvider(gateway=MockGateway())
    consensus, banks = await provider.load_forecasts("AAPL")
    
    # Check consensus
    assert consensus is not None
    assert consensus.ticker == "AAPL"
    assert consensus.mean_target == 120.0
    assert consensus.high_target == 150.0
    assert consensus.rating == "buy"
    assert consensus.analyst_count == 10
    
    # Check bank forecasts
    assert len(banks) == 2 # 3rd one is stale
    
    # Ordered by date desc
    assert banks[0].institution == "Morgan Stanley"
    assert banks[0].target_price == 130.0
    assert banks[0].upside == pytest.approx(30.0)
    assert banks[0].action == "Upgraded"
    
    assert banks[1].institution == "JPMorgan"
    assert banks[1].target_price == 140.0
    assert banks[1].upside == pytest.approx(40.0)
    assert banks[1].action == "Maintained"
