import asyncio
from app.infrastructure.market.yahoo_market_gateway import YahooMarketDataGateway

async def main():
    gateway = YahooMarketDataGateway()
    profile = await gateway.load_profile("FSLR") # First Solar (not in universe probably)
    print(profile)

asyncio.run(main())
