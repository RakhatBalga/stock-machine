import httpx

from app.domain.entities import MarketPricePoint, MarketSeries

INTERVALS = {"1d": "5m", "5d": "30m", "1mo": "1d", "3mo": "1d", "1y": "1d", "5y": "1wk"}


class YahooMarketDataGateway:
    endpoint = "https://query1.finance.yahoo.com/v8/finance/chart"

    async def _authenticate(self, client: httpx.AsyncClient) -> tuple[str, dict]:
        await client.get(
            "https://fc.yahoo.com",
            headers={"Accept": "text/html,application/xhtml+xml", "User-Agent": "Mozilla/5.0"},
        )
        response = await client.get(
            "https://query1.finance.yahoo.com/v1/test/getcrumb",
            headers={"Accept": "text/plain,*/*", "User-Agent": "Mozilla/5.0"},
        )
        if response.status_code == 200:
            return response.text.strip(), dict(client.cookies)
        return "", {}

    async def load_profile(self, ticker: str) -> dict:
        headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
        async with httpx.AsyncClient(timeout=15, follow_redirects=True, headers=headers) as client:
            crumb, cookies = await self._authenticate(client)
            response = await client.get(
                f"https://query2.finance.yahoo.com/v10/finance/quoteSummary/{ticker}",
                params={"modules": "assetProfile,price", "crumb": crumb},
                cookies=cookies
            )
            if response.status_code != 200:
                return {"name": ticker, "sector": "Unknown", "industry": "Unknown"}
            data = response.json().get("quoteSummary", {})
            if not data.get("result"):
                return {"name": ticker, "sector": "Unknown", "industry": "Unknown"}
            
            result = data["result"][0]
            profile = result.get("assetProfile", {})
            price = result.get("price", {})
            
            name = price.get("shortName") or price.get("longName") or ticker
            sector = profile.get("sector") or "Unknown"
            industry = profile.get("industry") or "Unknown"
            
            return {"name": name, "sector": sector, "industry": industry}

    async def load_market_series(self, ticker: str, period: str) -> MarketSeries:
        params = {"range": period, "interval": INTERVALS[period], "includePrePost": "false", "events": "div,splits"}
        headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
        async with httpx.AsyncClient(timeout=15, follow_redirects=True, headers=headers) as client:
            response = await client.get(f"{self.endpoint}/{ticker}", params=params)
            response.raise_for_status()
        chart = response.json().get("chart", {})
        if chart.get("error") or not chart.get("result"):
            raise ValueError(f"Market data is unavailable for {ticker}")
        result = chart["result"][0]
        meta = result.get("meta", {})
        timestamps = result.get("timestamp") or []
        closes = ((result.get("indicators") or {}).get("quote") or [{}])[0].get("close") or []
        points = [MarketPricePoint(timestamp=timestamp, close=float(close)) for timestamp, close in zip(timestamps, closes, strict=False) if close is not None]
        current = meta.get("regularMarketPrice") or (points[-1].close if points else None)
        if current is None:
            raise ValueError(f"Current price is unavailable for {ticker}")
        return MarketSeries(
            ticker=ticker,
            name=meta.get("longName") or meta.get("shortName") or ticker,
            currency=meta.get("currency") or "USD",
            current_price=float(current),
            previous_close=float(meta["chartPreviousClose"]) if meta.get("chartPreviousClose") is not None else None,
            market_time=int(meta.get("regularMarketTime") or (points[-1].timestamp if points else 0)),
            points=points,
        )
