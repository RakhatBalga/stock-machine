import asyncio

from app.application.ports import MarketDataGateway

ALLOWED_PERIODS = {"1d", "5d", "1mo", "3mo", "1y", "5y"}


class GetMarketData:
    def __init__(self, gateway: MarketDataGateway) -> None:
        self.gateway = gateway

    async def execute(self, symbols: list[str], period: str) -> dict:
        normalized = list(dict.fromkeys(symbol.strip().upper() for symbol in symbols if symbol.strip()))
        if not normalized or len(normalized) > 12:
            raise ValueError("Provide between 1 and 12 tickers")
        if period not in ALLOWED_PERIODS:
            raise ValueError("Unsupported market data period")
        series = await asyncio.gather(*(self.gateway.load_market_series(symbol, period) for symbol in normalized))
        return {"period": period, "provider": "Yahoo Finance", "items": [item.to_dict() for item in series]}
