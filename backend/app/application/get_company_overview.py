from app.application.ports import CompanyDataGateway
from app.domain.entities import CompanyOverview
from app.domain.signals import classify_insider_activity


class GetCompanyOverview:
    def __init__(self, gateway: CompanyDataGateway) -> None:
        self.gateway = gateway

    async def execute(self, ticker: str) -> CompanyOverview:
        overview = await self.gateway.load_company_overview(ticker.strip().upper())
        return CompanyOverview(
            ticker=overview.ticker, cik=overview.cik, name=overview.name,
            exchange=overview.exchange, industry=overview.industry,
            updated_at=overview.updated_at,
            transactions=classify_insider_activity(overview.transactions),
            financials=overview.financials, quarters=overview.quarters,
            filings=overview.filings,
        )
