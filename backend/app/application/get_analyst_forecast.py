from app.application.ports import AnalystForecastGateway


class GetAnalystForecast:
    def __init__(self, gateway: AnalystForecastGateway) -> None:
        self.gateway = gateway

    async def execute(self, ticker: str) -> dict:
        normalized = ticker.strip().upper()
        if not normalized or len(normalized) > 12:
            raise ValueError("Invalid ticker")
        return (await self.gateway.load_forecast(normalized)).to_dict()
