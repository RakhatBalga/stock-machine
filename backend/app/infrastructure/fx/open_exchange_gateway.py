import httpx


class OpenExchangeRateGateway:
    async def load_usd_rates(self, currencies: set[str]) -> tuple[dict[str, float], str]:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get("https://open.er-api.com/v6/latest/USD")
            response.raise_for_status()
        payload = response.json()
        if payload.get("result") != "success":
            raise RuntimeError("Exchange-rate provider failed")
        rates = {code: float(payload["rates"][code]) for code in sorted(currencies) if code in payload["rates"]}
        rates.pop("RUB", None)
        return rates, payload["time_last_update_utc"]
