from datetime import UTC, datetime

import httpx

from app.domain.entities import AnalystForecast, AnalystRating

MAJOR_INSTITUTIONS = (
    "goldman",
    "morgan stanley",
    "jpmorgan",
    "bank of america",
    "bofa",
    "ubs",
    "barclays",
    "wells fargo",
    "citigroup",
    "citi",
    "deutsche bank",
    "hsbc",
    "rbc capital",
    "mizuho",
    "jefferies",
    "keybanc",
    "baird",
    "truist",
    "scotiabank",
    "td cowen",
    "bernstein",
    "evercore",
    "raymond james",
)


def raw_value(value):
    if isinstance(value, dict):
        return value.get("raw")
    return value


class YahooAnalystForecastGateway:
    endpoint = "https://query2.finance.yahoo.com/v10/finance/quoteSummary"

    def __init__(self) -> None:
        self.headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
        self.crumb: str | None = None
        self.cookies: dict[str, str] = {}

    async def _authenticate(self, client: httpx.AsyncClient) -> None:
        await client.get(
            "https://fc.yahoo.com",
            headers={"Accept": "text/html,application/xhtml+xml", "User-Agent": "Mozilla/5.0"},
        )
        response = await client.get(
            "https://query1.finance.yahoo.com/v1/test/getcrumb",
            headers={"Accept": "text/plain,*/*", "User-Agent": "Mozilla/5.0"},
        )
        response.raise_for_status()
        self.crumb = response.text.strip()
        self.cookies = dict(client.cookies)

    async def load_forecast(self, ticker: str) -> AnalystForecast:
        async with httpx.AsyncClient(
            timeout=18,
            follow_redirects=True,
            headers=self.headers,
            cookies=self.cookies,
        ) as client:
            if not self.crumb:
                await self._authenticate(client)
            response = await client.get(
                f"{self.endpoint}/{ticker}",
                params={
                    "modules": "financialData,upgradeDowngradeHistory,recommendationTrend",
                    "crumb": self.crumb,
                },
            )
            if response.status_code in {401, 403}:
                await self._authenticate(client)
                response = await client.get(
                    f"{self.endpoint}/{ticker}",
                    params={
                        "modules": "financialData,upgradeDowngradeHistory,recommendationTrend",
                        "crumb": self.crumb,
                    },
                )
            response.raise_for_status()

        quote_summary = response.json().get("quoteSummary", {})
        if quote_summary.get("error") or not quote_summary.get("result"):
            raise ValueError(f"Analyst forecasts are unavailable for {ticker}")
        result = quote_summary["result"][0]
        financial = result.get("financialData") or {}
        trend = ((result.get("recommendationTrend") or {}).get("trend") or [{}])[0]
        history = (result.get("upgradeDowngradeHistory") or {}).get("history") or []
        ratings = []
        for item in history:
            firm = str(item.get("firm") or "").strip()
            if not firm or not any(name in firm.lower() for name in MAJOR_INSTITUTIONS):
                continue
            epoch = item.get("epochGradeDate")
            if not epoch:
                continue
            target = item.get("currentPriceTarget")
            previous_target = item.get("priorPriceTarget")
            ratings.append(
                AnalystRating(
                    firm=firm,
                    date=datetime.fromtimestamp(int(epoch), UTC),
                    rating=str(item.get("toGrade") or "Not rated"),
                    previous_rating=str(item.get("fromGrade") or "") or None,
                    action=str(item.get("priceTargetAction") or item.get("action") or "Updated"),
                    target=float(target) if target not in {None, 0} else None,
                    previous_target=float(previous_target) if previous_target not in {None, 0} else None,
                )
            )
            if len(ratings) == 8:
                break

        recommendations = {
            key: int(trend.get(key) or 0)
            for key in ("strongBuy", "buy", "hold", "sell", "strongSell")
        }
        return AnalystForecast(
            ticker=ticker,
            current_price=raw_value(financial.get("currentPrice")),
            target_low=raw_value(financial.get("targetLowPrice")),
            target_mean=raw_value(financial.get("targetMeanPrice")),
            target_median=raw_value(financial.get("targetMedianPrice")),
            target_high=raw_value(financial.get("targetHighPrice")),
            recommendation=financial.get("recommendationKey"),
            analyst_count=raw_value(financial.get("numberOfAnalystOpinions")),
            recommendations=recommendations,
            ratings=ratings,
        )
