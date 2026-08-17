from app.application.ports import ExchangeRateGateway

SUPPORTED_CURRENCIES = {"USD", "KZT", "EUR", "GBP", "CHF", "JPY", "CNY", "CAD", "AUD"}


class GetExchangeRates:
    def __init__(self, gateway: ExchangeRateGateway) -> None:
        self.gateway = gateway

    async def execute(self) -> dict:
        rates, updated_at = await self.gateway.load_usd_rates(SUPPORTED_CURRENCIES)
        return {"base": "USD", "rates": rates, "updatedAt": updated_at, "provider": "ExchangeRate-API"}
