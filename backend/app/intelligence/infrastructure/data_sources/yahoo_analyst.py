import logging
from datetime import UTC, datetime, timedelta

from app.infrastructure.market.yahoo_analyst_gateway import YahooAnalystForecastGateway
from app.intelligence.application.ports import AnalystForecastDataSource
from app.intelligence.domain.entities import AnalystConsensus, BankForecast

logger = logging.getLogger(__name__)


class YahooAnalystForecastProvider(AnalystForecastDataSource):
    def __init__(self, gateway: YahooAnalystForecastGateway | None = None) -> None:
        self.gateway = gateway or YahooAnalystForecastGateway()

    async def load_forecasts(self, ticker: str) -> tuple[AnalystConsensus | None, list[BankForecast]]:
        try:
            raw_forecast = await self.gateway.load_forecast(ticker)
        except Exception as e:
            logger.warning(f"Could not load analyst forecasts for {ticker}: {e}")
            return None, []

        consensus = None
        if raw_forecast.target_mean or raw_forecast.recommendation:
            consensus = AnalystConsensus(
                ticker=ticker,
                rating=raw_forecast.recommendation,
                mean_target=raw_forecast.target_mean,
                high_target=raw_forecast.target_high,
                low_target=raw_forecast.target_low,
                analyst_count=raw_forecast.analyst_count,
                updated_at=datetime.now(UTC),
            )

        bank_forecasts = []
        now = datetime.now(UTC)
        for rating in raw_forecast.ratings:
            # Filter out stale forecasts (> 180 days)
            if now - rating.date > timedelta(days=180):
                continue

            upside = None
            if rating.target and raw_forecast.current_price:
                upside = ((rating.target / raw_forecast.current_price) - 1.0) * 100.0

            action = rating.action
            if not action or action.lower() in ("updated", "maintained"):
                # derive action from target changes if possible
                if rating.target and rating.previous_target:
                    if rating.target > rating.previous_target:
                        action = "Raised"
                    elif rating.target < rating.previous_target:
                        action = "Lowered"
                    else:
                        action = "Maintained"
                else:
                    action = "Maintained"

            bank_forecasts.append(
                BankForecast(
                    institution=self._normalize_institution(rating.firm),
                    rating=rating.rating,
                    target_price=rating.target,
                    previous_target=rating.previous_target,
                    upside=upside,
                    published_at=rating.date,
                    source_url=f"https://finance.yahoo.com/quote/{ticker}",
                    action=action,
                )
            )

        # Sort by most recent
        bank_forecasts.sort(key=lambda x: x.published_at, reverse=True)
        return consensus, bank_forecasts

    def _normalize_institution(self, firm: str) -> str:
        firm_lower = firm.lower()
        if "jpmorgan" in firm_lower or "j.p. morgan" in firm_lower:
            return "JPMorgan"
        if "morgan stanley" in firm_lower:
            return "Morgan Stanley"
        if "goldman" in firm_lower:
            return "Goldman Sachs"
        if "bank of america" in firm_lower or "bofa" in firm_lower:
            return "Bank of America"
        if "citi" in firm_lower:
            return "Citi"
        if "wells fargo" in firm_lower:
            return "Wells Fargo"
        if "ubs" in firm_lower:
            return "UBS"
        if "barclays" in firm_lower:
            return "Barclays"
        if "deutsche bank" in firm_lower:
            return "Deutsche Bank"
        if "evercore" in firm_lower:
            return "Evercore ISI"
        if "jefferies" in firm_lower:
            return "Jefferies"
        if "mizuho" in firm_lower:
            return "Mizuho"
        if "td cowen" in firm_lower or "cowen" in firm_lower:
            return "TD Cowen"
        if "baird" in firm_lower:
            return "Baird"
        if "raymond james" in firm_lower:
            return "Raymond James"
        if "bernstein" in firm_lower:
            return "Bernstein"
        return firm.title()
