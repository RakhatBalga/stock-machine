from datetime import date


def parse_annual_financials(payload: dict) -> list[dict]:
    gaap = payload.get("facts", {}).get("us-gaap", {})

    def merged(tags: list[str]) -> list[dict]:
        return [fact for tag in tags for fact in gaap.get(tag, {}).get("units", {}).get("USD", [])]

    def annual_by_end(facts: list[dict]) -> dict[str, dict]:
        chosen: dict[str, dict] = {}
        for fact in facts:
            if fact.get("form") not in {"10-K", "20-F", "20-F/A"} or not fact.get("start") or not fact.get("end"):
                continue
            if (date.fromisoformat(fact["end"]) - date.fromisoformat(fact["start"])).days < 300:
                continue
            key = fact["end"][:4]
            current = chosen.get(key)
            if current is None or fact["end"] > current.get("end", "") or (
                fact["end"] == current.get("end", "") and fact.get("filed", "") > current.get("filed", "")
            ):
                chosen[key] = fact
        return chosen

    revenue = annual_by_end(merged(["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet"]))
    income = annual_by_end(merged(["NetIncomeLoss", "ProfitLoss"]))
    
    shares = payload.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", [])
    latest_shares = None
    if shares:
        shares = sorted(shares, key=lambda x: x.get("end", ""))
        latest_shares = shares[-1].get("val")

    years = sorted(revenue)[-4:]
    return [{"year": year, "revenue": revenue[year].get("val"), "netIncome": income.get(year, {}).get("val"), "sharesOutstanding": latest_shares if year == years[-1] else None} for year in years]


def parse_quarterly_reports(payload: dict, cik: str) -> list[dict]:
    gaap = payload.get("facts", {}).get("us-gaap", {})

    def merged(tags: list[str]) -> list[dict]:
        return [fact for tag in tags for fact in gaap.get(tag, {}).get("units", {}).get("USD", [])]

    def quarter_facts(tags: list[str]) -> dict[str, dict]:
        chosen: dict[str, dict] = {}
        for fact in merged(tags):
            if fact.get("form") != "10-Q" or fact.get("fp") not in {"Q1", "Q2", "Q3"}:
                continue
            if not fact.get("start") or not fact.get("end") or not fact.get("fy"):
                continue
            days = (date.fromisoformat(fact["end"]) - date.fromisoformat(fact["start"])).days
            if not 60 <= days <= 120:
                continue
            key = f"{fact['fy']}-{fact['fp']}"
            current = chosen.get(key)
            if current is None or fact["end"] > current.get("end", "") or (
                fact["end"] == current.get("end", "") and fact.get("filed", "") > current.get("filed", "")
            ):
                chosen[key] = fact
        return chosen

    def instant_by_end(tags: list[str]) -> dict[str, dict]:
        chosen: dict[str, dict] = {}
        for fact in merged(tags):
            if fact.get("form") not in {"10-Q", "10-K"} or not fact.get("end"):
                continue
            key = fact["end"]
            if key not in chosen or fact.get("filed", "") > chosen[key].get("filed", ""):
                chosen[key] = fact
        return chosen

    revenue = quarter_facts(["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet"])
    income = quarter_facts(["NetIncomeLoss", "ProfitLoss"])
    assets = instant_by_end(["Assets"])
    cash = instant_by_end(["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"])
    operating_cash_flow = quarter_facts(["NetCashProvidedByUsedInOperatingActivities"])
    reports = []
    for key in sorted(revenue, reverse=True)[:12]:
        fact = revenue[key]; accession = fact.get("accn", "").replace("-", "")
        reports.append({
            "id": key, "fiscalYear": fact.get("fy"), "period": fact.get("fp"),
            "start": fact.get("start"), "end": fact.get("end"), "filed": fact.get("filed"),
            "revenue": fact.get("val"), "netIncome": income.get(key, {}).get("val"),
            "assets": assets.get(fact.get("end", ""), {}).get("val"),
            "cash": cash.get(fact.get("end", ""), {}).get("val"), "form": "10-Q",
            "operatingCashFlow": operating_cash_flow.get(key, {}).get("val"),
            "filingUrl": f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession}/" if accession else "https://www.sec.gov/edgar/search/",
        })
    return reports
