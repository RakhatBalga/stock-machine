from typing import ClassVar

import httpx

from app.domain.entities import CompanySearchResult


class YahooFinanceSearchGateway:
    endpoint = "https://query2.finance.yahoo.com/v1/finance/search"
    supported_exchanges: ClassVar[set[str]] = {"NASDAQ", "NYSE", "NYSE American", "NYSE Arca"}

    async def search_companies(self, query: str) -> list[CompanySearchResult]:
        params = {"q": query, "quotesCount": 8, "newsCount": 0, "enableFuzzyQuery": "true"}
        headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
        async with httpx.AsyncClient(timeout=10, follow_redirects=True, headers=headers) as client:
            response = await client.get(self.endpoint, params=params)
            response.raise_for_status()
        results = []
        for quote in response.json().get("quotes", []):
            if (
                quote.get("quoteType") != "EQUITY"
                or not quote.get("symbol")
                or quote.get("exchDisp") not in self.supported_exchanges
            ):
                continue
            results.append(CompanySearchResult(
                ticker=quote["symbol"].upper(),
                name=quote.get("longname") or quote.get("shortname") or quote["symbol"],
                exchange=quote.get("exchDisp") or quote.get("exchange") or "—",
                industry=quote.get("industryDisp") or quote.get("industry") or quote.get("sectorDisp") or "Public company",
            ))
        return results
