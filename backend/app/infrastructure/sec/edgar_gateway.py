import asyncio
from datetime import UTC, datetime

import httpx

from app.domain.entities import CompanyOverview
from app.infrastructure.sec.form4_parser import parse_form4
from app.infrastructure.sec.xbrl_parser import parse_annual_financials, parse_quarterly_reports

FEATURED_COMPANIES = {
    "NVDA": {"cik":"1045810", "name":"NVIDIA Corporation", "exchange":"NASDAQ", "industry":"Semiconductors & AI infrastructure"},
    "PLTR": {"cik":"1321655", "name":"Palantir Technologies", "exchange":"NASDAQ", "industry":"Enterprise software & AI"},
    "MU": {"cik":"723125", "name":"Micron Technology", "exchange":"NASDAQ", "industry":"Memory & storage"},
    "NBIS": {"cik":"1513845", "name":"Nebius Group N.V.", "exchange":"NASDAQ", "industry":"AI cloud infrastructure"},
    "CRWV": {"cik":"1769628", "name":"CoreWeave, Inc.", "exchange":"NASDAQ", "industry":"AI cloud infrastructure"},
    "APLD": {"cik":"1144879", "name":"Applied Digital Corporation", "exchange":"NASDAQ", "industry":"Data centers"},
}


class SecEdgarGateway:
    def __init__(self, user_agent: str) -> None:
        self.headers = {"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"}
        self._company_index: dict[str, dict] = dict(FEATURED_COMPANIES)
        self._index_loaded = False

    async def load_company_overview(self, ticker: str) -> CompanyOverview:
        async with httpx.AsyncClient(headers=self.headers, timeout=20, follow_redirects=True) as client:
            company = await self._resolve_company(client, ticker)
            cik = company["cik"].zfill(10)
            submissions_response, facts_response = await asyncio.gather(
                client.get(f"https://data.sec.gov/submissions/CIK{cik}.json"),
                client.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"),
            )
            submissions_response.raise_for_status(); submissions = submissions_response.json()
            recent = submissions["filings"]["recent"]
            form4_indices = [index for index, form in enumerate(recent["form"]) if form in {"4", "4/A"}][:40]

            async def load_form4(index: int):
                url = self._archive_url(company["cik"], recent["accessionNumber"][index], recent["primaryDocument"][index])
                response = await client.get(url)
                return parse_form4(response.text, url) if response.is_success else []

            # Read small batches to respect SEC fair-access guidance and stop as
            # soon as the activity feed has enough open-market trades.
            transactions = []
            for offset in range(0, len(form4_indices), 5):
                batch = form4_indices[offset : offset + 5]
                parsed = await asyncio.gather(*(load_form4(index) for index in batch))
                transactions.extend(trade for filing in parsed for trade in filing)
                if len(transactions) >= 10:
                    break
        report_indices = [index for index, form in enumerate(recent["form"]) if form in {"10-K", "10-Q", "8-K", "20-F", "20-F/A", "6-K"}][:5]
        filings = [{"form":recent["form"][i], "date":recent["filingDate"][i], "description":recent["primaryDocDescription"][i], "url":self._archive_url(company["cik"], recent["accessionNumber"][i], recent["primaryDocument"][i])} for i in report_indices]
        facts = facts_response.json() if facts_response.is_success else {}
        exchanges = submissions.get("exchanges") or []
        return CompanyOverview(ticker=ticker, cik=company["cik"], name=submissions.get("name", company["name"]), exchange=exchanges[0] if exchanges else company["exchange"], industry=submissions.get("sicDescription") or company["industry"], updated_at=datetime.now(UTC), transactions=transactions, financials=parse_annual_financials(facts), quarters=parse_quarterly_reports(facts, company["cik"]), filings=filings)

    async def load_filing_texts(self, filings: list[dict], limit: int = 2) -> list[dict]:
        relevant = [item for item in filings if item.get("form") in {"10-Q", "10-K", "20-F", "20-F/A"}][:limit]
        async with httpx.AsyncClient(headers=self.headers, timeout=20, follow_redirects=True) as client:
            responses = await asyncio.gather(
                *(client.get(item["url"]) for item in relevant), return_exceptions=True
            )
        documents = []
        for filing, response in zip(relevant, responses, strict=False):
            if isinstance(response, Exception) or not response.is_success:
                continue
            documents.append({**filing, "text": response.text[:2_000_000]})
        return documents

    async def _resolve_company(self, client: httpx.AsyncClient, ticker: str) -> dict:
        normalized = ticker.strip().upper()
        if normalized in self._company_index:
            return self._company_index[normalized]
        if not self._index_loaded:
            response = await client.get("https://www.sec.gov/files/company_tickers.json")
            response.raise_for_status()
            for item in response.json().values():
                symbol = str(item.get("ticker", "")).upper()
                if symbol:
                    self._company_index[symbol] = {
                        "cik": str(item["cik_str"]),
                        "name": item.get("title") or symbol,
                        "exchange": "U.S. market",
                        "industry": "Public company",
                    }
            self._index_loaded = True
        if normalized not in self._company_index:
            raise ValueError("Ticker is not available in SEC EDGAR")
        return self._company_index[normalized]

    @staticmethod
    def _archive_url(cik: str, accession: str, document: str) -> str:
        # EDGAR may expose an XSL-transformed display path; the raw filing document
        # lives at the accession root and is the stable machine-readable source.
        raw_document = document.rsplit("/", 1)[-1]
        return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{raw_document}"
