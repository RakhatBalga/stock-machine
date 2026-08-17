import pytest
from app.infrastructure.market.yahoo_market_gateway import YahooMarketDataGateway

@pytest.mark.asyncio
async def test_yahoo_market_data_gateway_load_profile():
    gateway = YahooMarketDataGateway()
    
    # "FSLR" (First Solar) is typically not in the universe but is a real ticker
    profile = await gateway.load_profile("FSLR")
    
    assert profile is not None
    assert profile.get("name") is not None
    assert "Solar" in profile.get("name") or "First Solar" in profile.get("name")
    assert profile.get("sector") == "Technology"
    assert profile.get("industry") == "Solar"

@pytest.mark.asyncio
async def test_yahoo_market_data_gateway_load_profile_invalid_ticker():
    gateway = YahooMarketDataGateway()
    
    # Invalid ticker
    profile = await gateway.load_profile("INVALID_TICKER_123")
    
    assert profile is not None
    assert profile.get("sector") == "Unknown"
    assert profile.get("industry") == "Unknown"
