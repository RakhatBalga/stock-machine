"""
Market Discovery Pipeline — main orchestrator.

Pipeline:
  1. Load IntelligenceUniverse (portfolio-independent)
  2. Cheap screening batch → candidate pool
  3. Detect trends from candidate texts + news (requires ≥2 companies)
  4. For each trend: build beneficiary chains (discovers new companies)
  5. Deep analysis only for top-N candidates
  6. Mark is_new_discovery = ticker not in portfolio_tickers
  7. Attach discovery chain, score velocity, portfolio status
  8. Return sorted opportunities

Portfolio tickers are ONLY used at step 6 for labelling.
They are never used to seed, filter, or score opportunities.
"""
import asyncio
from datetime import UTC, datetime

from app.intelligence.application.ports import (
    IntelligenceDataSource,
    ResearchCompany,
    SignalSnapshotRepository,
)
from app.intelligence.domain.entities import (
    BeneficiaryLevel,
    DiscoveryChain,
    DiscoveryStep,
    Evidence,
    EvidenceKind,
    Opportunity,
    PortfolioStatus,
    SignalSnapshot,
)
from app.intelligence.domain.services.fundamentals import calculate_acceleration, compare_sec_reports
from app.intelligence.domain.services.management import analyze_management_commentary
from app.intelligence.domain.services.scoring import DEFAULT_SCORING_SERVICE, clamp
from app.intelligence.domain.services.trends import (
    build_beneficiary_chains,
    calculate_exposure,
    detect_trends,
)
from app.intelligence.domain.universe import (
    COMPANY_UNIVERSE,
    SCREENING_CONFIG,
    UNIVERSE_TICKERS,
    get_universe_companies,
)


def _insider_score(transactions: list[dict]) -> float:
    buys = sum(float(item.get("value") or 0) for item in transactions if item.get("type") == "BUY")
    sells = sum(float(item.get("value") or 0) for item in transactions if item.get("type") == "SELL")
    total = buys + sells
    return 50 if not total else clamp(50 + (buys - sells) / total * 35)


def _management_score(commentary: dict) -> float:
    mapping = {
        "improving": 80, "raised": 85, "increasing": 75,
        "stable": 55, "maintained": 55,
        "weakening": 25, "lowered": 20, "decreasing": 30,
        "unknown": 50,
    }
    values = [mapping.get(commentary.get(key, "unknown"), 50)
              for key in ("demand", "guidance", "capex", "marginOutlook", "backlog")]
    confidence = commentary.get("confidence", 0)
    return clamp(50 + (sum(values) / len(values) - 50) * confidence)


def _valuation_score(company: ResearchCompany) -> float:
    score = 50.0
    if company.pe_ratio is not None and company.pe_ratio > 0:
        score = 50.0 + (30.0 - company.pe_ratio)
    elif company.ps_ratio is not None and company.ps_ratio > 0:
        score = 50.0 + (5.0 - company.ps_ratio) * 5.0
    return clamp(score, 10, 90)

def _portfolio_status(ticker: str, portfolio_tickers: set[str]) -> PortfolioStatus:
    if ticker in portfolio_tickers:
        return PortfolioStatus.OWNED
    return PortfolioStatus.NEW

def _market_cap_category(market_cap: float | None) -> str | None:
    if not market_cap:
        return None
    if market_cap >= 200_000_000_000:
        return "Mega Cap"
    if market_cap >= 10_000_000_000:
        return "Large Cap"
    if market_cap >= 2_000_000_000:
        return "Mid Cap"
    if market_cap >= 250_000_000:
        return "Small Cap"
    return "Micro Cap"


async def _load_with_fallback(
    data_source: IntelligenceDataSource,
    ticker: str,
) -> ResearchCompany | None:
    try:
        return await data_source.load_company(ticker)
    except Exception:
        return None


class GetOpportunities:
    def __init__(
        self,
        data_source: IntelligenceDataSource,
        snapshots: SignalSnapshotRepository,
        llm_provider=None,
        llm_cache=None,
        analyst_source=None,
    ) -> None:
        self.data_source = data_source
        self.snapshots = snapshots
        self.llm_provider = llm_provider
        self.llm_cache = llm_cache
        self.analyst_source = analyst_source

    async def execute(
        self,
        symbols: list[str] | None = None,  # DEPRECATED: kept for backward compat only
        *,
        portfolio_tickers: list[str] | None = None,  # labelling only, NOT discovery source
        minimum_score: float = 0,
        sector: str | None = None,
        trend_id: str | None = None,
        beneficiary_level: str | None = None,
        search: str | None = None,
        discovery_only: bool = False,
        score_velocity_min: float | None = None,
        market_cap_tier: str | None = None,
        offset: int = 0,
        limit: int = 25,
        # Screening config overrides
        candidate_limit: int | None = None,
        deep_analysis_limit: int | None = None,
    ) -> dict:
        portfolio_set = {t.strip().upper() for t in (portfolio_tickers or [])}
        _candidate_limit = candidate_limit or SCREENING_CONFIG["candidate_limit"]
        _deep_limit = deep_analysis_limit or SCREENING_CONFIG["deep_analysis_limit"]

        # ── Step 1: Universe (independent of portfolio) ────────────────────
        universe_companies = get_universe_companies(
            sector=sector,
            market_cap_tier=market_cap_tier,
        )
        all_tickers = [c.ticker for c in universe_companies]
        universe_size = len(all_tickers)

        # ── Step 2: Cheap screening — load market data concurrently ────────
        # Use the data source to load momentum; fallback to None if unavailable.
        # We limit concurrency to avoid rate limits (batch of 15 at a time).
        BATCH_SIZE = 15

        async def _load_price_batch(batch: list[str]) -> list[tuple[str, float | None]]:
            results = await asyncio.gather(
                *(self.data_source.load_current_price(t) for t in batch),
                return_exceptions=True,
            )
            return [(t, r if isinstance(r, float) else None) for t, r in zip(batch, results, strict=False)]

        price_pairs: list[tuple[str, float | None]] = []
        for i in range(0, len(all_tickers), BATCH_SIZE):
            batch = all_tickers[i : i + BATCH_SIZE]
            price_pairs.extend(await _load_price_batch(batch))

        # Simple screening score: boost tickers that returned a price
        # (non-None price = liquid/active company). Full screening uses
        # the ScreeningResult composite score when richer data is available.
        def _quick_screen_score(ticker: str, price: float | None) -> float:
            # Universe companies are already filtered by market_cap_tier.
            # For now, score = 50 (neutral) for all; momentum is added when
            # load_company returns later for the candidate subset.
            return 50.0 if price is None else 55.0

        scored = sorted(
            [(ticker, _quick_screen_score(ticker, price)) for ticker, price in price_pairs],
            key=lambda x: x[1],
            reverse=True,
        )
        candidate_tickers = [ticker for ticker, _ in scored[:_candidate_limit]]
        candidate_count = len(candidate_tickers)

        # ── Step 3: Deep analysis — load full data for top candidates ──────
        deep_tickers = candidate_tickers[:_deep_limit]
        companies_raw = await asyncio.gather(
            *(_load_with_fallback(self.data_source, ticker) for ticker in deep_tickers),
        )
        companies: list[ResearchCompany] = [c for c in companies_raw if c is not None]
        deep_count = len(companies)

        # ── Step 4: Detect trends from deep-analysed corpus ───────────────
        trend_documents = [
            {
                "ticker": company.ticker,
                "industry": company.industry,
                "texts": company.texts,
                "dates": company.source_dates,
                "news": company.news,
                "has_filing_text": company.has_filing_text,
            }
            for company in companies
        ]
        trends = detect_trends(trend_documents)

        # ── Step 5: Beneficiary chain — discover additional companies ──────
        # For each trend, find ALL universe companies that could benefit,
        # even if they weren't in the deep-analysis set.
        all_universe = get_universe_companies()
        discovered_beneficiaries: dict[str, dict] = {}  # ticker → {company, exposure, chain}

        for trend in trends:
            chains = build_beneficiary_chains(trend, all_universe)
            for uni_company, exposure, chain in chains:
                ticker = uni_company.ticker
                if ticker not in discovered_beneficiaries:
                    discovered_beneficiaries[ticker] = {
                        "uni_company": uni_company,
                        "trend": trend,
                        "exposure": exposure,
                        "chain": chain,
                    }
                elif exposure.score > discovered_beneficiaries[ticker]["exposure"].score:
                    discovered_beneficiaries[ticker].update(
                        trend=trend, exposure=exposure, chain=chain
                    )

        # ── LLM Market Discovery (Scan beyond predefined universe) ─────────
        if self.llm_provider and not discovery_only:
            from app.intelligence.domain.services.trends import TREND_TAXONOMY
            from app.intelligence.domain.entities import BeneficiaryLevel, CompanyTrendExposure, DiscoveryChain, DiscoveryStep
            from app.intelligence.domain.universe import UniverseCompany
            
            # Limit to top 3 trends to cap API latency
            for trend in trends[:3]:
                taxonomy = TREND_TAXONOMY.get(trend.id, {})
                supply_chain = taxonomy.get("supply_chain", {})
                
                nodes = []
                for order in ("direct", "second_order", "third_order"):
                    for item in supply_chain.get(order, []):
                        nodes.append(item[0])
                        
                if nodes:
                    try:
                        new_tickers = await self.llm_provider.discover_trend_beneficiaries(trend.name, nodes)
                        for nt in new_tickers:
                            nt_upper = nt.upper().strip()
                            if not any(u.ticker == nt_upper for u in all_universe):
                                mock_uni = UniverseCompany(
                                    ticker=nt_upper,
                                    name=nt_upper,
                                    cik="",
                                    sector="Unknown",
                                    industry="Unknown",
                                    exchange="",
                                    market_cap_tier="unknown",
                                    description="Discovered via LLM Market Scan",
                                )
                                exposure = CompanyTrendExposure(
                                    trend_id=trend.id,
                                    level=BeneficiaryLevel.SECOND_ORDER,
                                    score=70.0,
                                    rationale=f"Identified by Intelligence Engine as key beneficiary for {trend.name}",
                                )
                                chain = DiscoveryChain(
                                    trend_id=trend.id,
                                    steps=(DiscoveryStep(node="Market Scan", keywords=(), matched_terms=()),)
                                )
                                if nt_upper not in discovered_beneficiaries:
                                    discovered_beneficiaries[nt_upper] = {
                                        "uni_company": mock_uni,
                                        "trend": trend,
                                        "exposure": exposure,
                                        "chain": chain,
                                    }
                    except Exception as e:
                        import logging
                        logging.getLogger(__name__).warning(f"LLM discovery failed for {trend.name}: {e}")

        # ── Step 6: Build opportunities ────────────────────────────────────
        opportunities = []
        processed_tickers: set[str] = set()

        # 6a: Opportunities from deep-analysed companies
        company_by_ticker = {c.ticker: c for c in companies}


        # Pre-fetch LLM management commentary
        async def fetch_management(c):
            from app.intelligence.domain.management import calculate_management_change_score
            from app.infrastructure.sec.mda_extractor import extract_mda_and_commentary
            from app.intelligence.domain.services.management import analyze_management_commentary
            import logging
            
            if not self.llm_provider:
                legacy = analyze_management_commentary(c.filing_texts)
                return c.ticker, legacy, _management_score(legacy)
                
            texts = [f.get("text", "") for f in c.filing_texts if f.get("text")]
            if not texts:
                legacy = analyze_management_commentary(c.filing_texts)
                return c.ticker, legacy, _management_score(legacy)
                
            current_text = extract_mda_and_commentary(texts[0])
            previous_text = extract_mda_and_commentary(texts[1]) if len(texts) > 1 else None
            
            try:
                if self.llm_cache:
                    analysis = await self.llm_cache.get(current_text, previous_text, "v1")
                    if analysis:
                        return c.ticker, analysis.model_dump(mode="json"), calculate_management_change_score(analysis)
                        
                analysis = await self.llm_provider.analyze(current_text, previous_text)
                
                if self.llm_cache:
                    await self.llm_cache.set(current_text, previous_text, "v1", analysis)
                    
                return c.ticker, analysis.model_dump(mode="json"), calculate_management_change_score(analysis)
            except Exception as e:
                logging.error(f"LLM extraction failed for {c.ticker}: {e}")
                legacy = analyze_management_commentary(c.filing_texts)
                return c.ticker, legacy, _management_score(legacy)

        # Pre-fetch analyst forecasts
        async def fetch_analyst(t: str):
            if not self.analyst_source:
                return t, None, []
            consensus, banks = await self.analyst_source.load_forecasts(t)
            return t, consensus, banks

        mgmt_results, analyst_results = await asyncio.gather(
            asyncio.gather(*(fetch_management(c) for c in companies)),
            asyncio.gather(*(fetch_analyst(c.ticker) for c in companies)),
        )
        mgmt_by_ticker = {ticker: {"commentary": comm, "score": score} for ticker, comm, score in mgmt_results}
        analyst_by_ticker = {ticker: {"consensus": consensus, "banks": banks} for ticker, consensus, banks in analyst_results}

        for company in companies:
            company_trends = [
                t for t in trends
                if any(f.startswith(f"{company.ticker}:") for f in t.factors)
            ]
            if not company_trends:
                if company.ticker in discovered_beneficiaries:
                    company_trends = [discovered_beneficiaries[company.ticker]["trend"]]
                else:
                    continue

            acceleration = calculate_acceleration(company.quarters, company.annuals)
            comparison = compare_sec_reports(company.quarters)
            
            mgmt_data = mgmt_by_ticker.get(company.ticker, {})
            commentary = mgmt_data.get("commentary", {})
            management_change_score = mgmt_data.get("score", 50.0)

            analyst_data = analyst_by_ticker.get(company.ticker, {})
            analyst_consensus = analyst_data.get("consensus")
            bank_forecasts = analyst_data.get("banks", [])

            for trend in company_trends[:2]:
                if company.ticker in processed_tickers:
                    continue
                processed_tickers.add(company.ticker)

                # Use beneficiary chain exposure if available; else calculate directly
                disc = discovered_beneficiaries.get(company.ticker)
                if disc and disc["trend"].id == trend.id:
                    exposure = disc["exposure"]
                    chain: DiscoveryChain | None = disc["chain"]
                else:
                    exposure = calculate_exposure(company.ticker, company.texts, trend)
                    chain = DiscoveryChain(
                        steps=(
                            DiscoveryStep(label=trend.name, kind="trend"),
                            DiscoveryStep(label=company.sector, kind="industry"),
                            DiscoveryStep(label=company.ticker, kind="company"),
                        ),
                        relation_type="demand_beneficiary",
                        order=exposure.level,
                    )
                
                # --- Explicit Evidence Tracking ---
                if not exposure.evidence_quote:
                    from app.intelligence.domain.services.trends import TREND_TAXONOMY, extract_evidence_quote
                    import dataclasses
                    terms = TREND_TAXONOMY.get(trend.id, {}).get("terms", ())
                    all_texts = list(company.texts) + [
                        n.get("title", "") + " " + n.get("content", "") 
                        for n in company.news
                    ]
                    quote = extract_evidence_quote(all_texts, terms)
                    if quote:
                        exposure = dataclasses.replace(exposure, evidence_quote=quote)
                # ----------------------------------

                components = {
                    "trendExposure": exposure.score,
                    "fundamentalAcceleration": clamp(50 + acceleration.revenue_acceleration * 1.5),
                    "managementSignals": _management_score(commentary),
                    "valuation": _valuation_score(company),
                    "marketMomentum": clamp(50 + (company.momentum or 0)),
                    "insiderActivity": _insider_score(company.transactions),
                }
                score = DEFAULT_SCORING_SERVICE.calculate(components)

                # Score velocity (7-day delta)
                prev_score = await self.snapshots.get_recent_score(company.ticker, trend.id, days_ago=7)
                velocity = round(score.total - prev_score, 1) if prev_score is not None else 0.0

                filing_url = comparison.filing_url or (
                    company.filings[0].get("url") if company.filings else None
                )
                evidence = [
                    Evidence(
                        label="Fundamental acceleration",
                        value=f"Revenue acceleration {acceleration.revenue_acceleration:+.1f} pp",
                        kind=EvidenceKind.CALCULATED_METRIC,
                        source_url=filing_url,
                    ),
                    Evidence(
                        label="Trend exposure",
                        value=exposure.explanation,
                        kind=EvidenceKind.MODEL_INFERENCE,
                        source_url=company.news[0].get("url") if company.news else filing_url,
                    ),
                ]
                if company.news:
                    evidence.append(
                        Evidence(
                            label="Recent market evidence",
                            value=company.news[0].get("title", ""),
                            kind=EvidenceKind.FACT,
                            source_url=company.news[0].get("url"),
                        )
                    )
                if "sources" in commentary and commentary["sources"]:
                    management_source = commentary["sources"][0]
                    evidence.append(
                        Evidence(
                            label="Management commentary",
                            value=f"Demand: {commentary['demand']}; guidance: {commentary['guidance']}",
                            kind=EvidenceKind.MODEL_INFERENCE,
                            source_url=management_source.get("url"),
                        )
                    )
                elif "demand" in commentary and isinstance(commentary["demand"], dict):
                    # LLM extraction
                    demand = commentary["demand"]
                    guidance = commentary["guidance"]
                    ev_text = "Management commentary"
                    if demand.get("evidence"):
                        ev_text += f"\nDemand: {demand['evidence']}"
                    if guidance.get("evidence"):
                        ev_text += f"\nGuidance: {guidance['evidence']}"
                        
                    evidence.append(
                        Evidence(
                            label="Management Signals (LLM)",
                            value=f"Demand: {demand.get('value')}, Guidance: {guidance.get('value')}",
                            kind=EvidenceKind.MODEL_INFERENCE,
                            source_url=filing_url,
                        )
                    )

                why_now = [f"Trend score is {trend.score:.0f}/100", f"Revenue signal is {acceleration.signal}"]
                if company.momentum is not None:
                    why_now.append(f"Three-month market momentum is {company.momentum:+.1f}%")
                if velocity > 5:
                    why_now.append(f"Intelligence score rose +{velocity:.0f} in the past 7 days")

                risks = []
                if "risks" in commentary and isinstance(commentary["risks"], list):
                    # For legacy it's a list of strings, for LLM it's a list of strings too.
                    risks = commentary["risks"][:2]
                risks.append("Valuation input is neutral until a licensed feed is connected")
                if acceleration.signal == "decelerating":
                    risks.insert(0, "Revenue growth is decelerating")

                port_status = _portfolio_status(company.ticker, portfolio_set)
                is_new = port_status == PortfolioStatus.NEW

                opportunity = Opportunity(
                    ticker=company.ticker,
                    company=company.name,
                    sector=company.sector,
                    trend=trend,
                    exposure=exposure,
                    intelligence_score=score,
                    confidence=round((trend.confidence + exposure.score) / 2, 1),
                    why_now=why_now,
                    catalysts=commentary.get("growthDrivers", [])[:3] if isinstance(commentary.get("growthDrivers"), list) else [],
                    risks=risks,
                    evidence=evidence,
                    acceleration=acceleration,
                    sec_comparison=comparison,
                    current_price=company.current_price,
                    is_new_discovery=is_new,
                    portfolio_status=port_status,
                    discovery_chain=chain,
                    score_velocity=velocity,
                    management_commentary=commentary,
                    management_change_score=management_change_score,
                    updated_at=company.updated_at,
                    source_errors=company.source_errors,
                    market_cap=company.market_cap,
                    market_cap_category=_market_cap_category(company.market_cap),
                    analyst_consensus=analyst_consensus,
                    bank_forecasts=bank_forecasts,
                )
                stored = await self.snapshots.save(
                    SignalSnapshot(
                        ticker=company.ticker,
                        captured_at=datetime.now(UTC),
                        score=score.total,
                        components=score.components,
                        trend_id=trend.id,
                        share_price=company.current_price,
                        thesis="; ".join(why_now),
                        confidence=opportunity.confidence,
                        evidence=[item.to_dict() for item in evidence],
                        beneficiary_level=exposure.level.value,
                        trend_score=trend.score,
                        why_now=tuple(why_now),
                        catalysts=tuple(opportunity.catalysts),
                        risks=tuple(risks),
                        is_new_discovery=is_new,
                        discovery_chain=chain.to_dict() if chain else None,
                        score_velocity=velocity,
                        analyst_consensus_target=analyst_consensus.mean_target if analyst_consensus else None,
                        analyst_consensus_rating=analyst_consensus.rating if analyst_consensus else None,
                        analyst_expected_upside=None, # Not stored explicitly yet, computed on frontend or below
                        analyst_count=analyst_consensus.analyst_count if analyst_consensus else None,
                    )
                )
                opportunities.append({**opportunity.to_dict(), "snapshotStored": stored})

        # 6b: Beneficiary-only companies (discovered through chain, not in deep set)
        b_tickers = [t for t in discovered_beneficiaries.keys() if t not in processed_tickers and t in COMPANY_UNIVERSE]
        b_analyst_results = await asyncio.gather(*(fetch_analyst(t) for t in b_tickers))
        b_analyst_by_ticker = {t: {"consensus": consensus, "banks": banks} for t, consensus, banks in b_analyst_results}

        for ticker, disc in discovered_beneficiaries.items():
            if ticker in processed_tickers:
                continue
            uni_company = disc["uni_company"]
            if ticker not in COMPANY_UNIVERSE:
                continue
            # These companies don't have deep analysis data, so we build a
            # lightweight opportunity from the chain data only.
            trend = disc["trend"]
            exposure = disc["exposure"]
            chain = disc["chain"]

            # Score: trend + exposure only (no fundamental data available)
            components = {
                "trendExposure": exposure.score,
                "fundamentalAcceleration": 50,  # unknown
                "managementSignals": 50,
                "valuation": 50,
                "marketMomentum": 50,
                "insiderActivity": 50,
            }
            score = DEFAULT_SCORING_SERVICE.calculate(components)
            # Chain-discovered companies get a slight discount since we lack fundamentals
            discounted_total = round(score.total * 0.85, 1)
            score_discounted = type(score)(
                total=discounted_total,
                discovery=round(score.discovery * 0.85, 1),
                investment=round(score.investment * 0.85, 1),
                components=score.components,
                weights=score.weights,
            )

            prev_score = await self.snapshots.get_recent_score(ticker, trend.id, days_ago=7)
            velocity = round(score_discounted.total - prev_score, 1) if prev_score is not None else 0.0

            port_status = _portfolio_status(ticker, portfolio_set)
            is_new = port_status == PortfolioStatus.NEW

            why_now = [
                f"Discovered via supply-chain mapping: {chain.steps[2].label}",
                f"Trend: {trend.name} (score {trend.score:.0f})",
                f"Beneficiary level: {exposure.level.value.replace('_', ' ')}",
            ]
            if velocity > 5:
                why_now.append(f"Score rising: +{velocity:.0f} in 7 days")

            evidence = [
                Evidence(
                    label="Discovery chain",
                    value=" → ".join(s.label for s in chain.steps),
                    kind=EvidenceKind.MODEL_INFERENCE,
                )
            ]
            b_analyst_data = b_analyst_by_ticker.get(ticker, {})
            b_analyst_consensus = b_analyst_data.get("consensus")
            b_bank_forecasts = b_analyst_data.get("banks", [])

            # Use a minimal acceleration / comparison placeholder
            # (top-level imports are used — no local re-import needed)
            acceleration = calculate_acceleration([], [])
            comparison = compare_sec_reports([])

            opportunity = Opportunity(
                ticker=ticker,
                company=uni_company.name,
                sector=uni_company.sector,
                trend=trend,
                exposure=exposure,
                intelligence_score=score_discounted,
                confidence=round((trend.confidence + exposure.score) / 2 * 0.85, 1),
                why_now=why_now,
                catalysts=[f"Beneficiary of {trend.name}"],
                risks=["Limited fundamental data — chain-discovery only", "Deep analysis not yet run for this ticker"],
                evidence=evidence,
                acceleration=acceleration,
                sec_comparison=comparison,
                current_price=None,
                is_new_discovery=is_new,
                portfolio_status=port_status,
                discovery_chain=chain,
                score_velocity=velocity,
                source_errors=("fundamentals_not_loaded",),
                market_cap=None, # Chain-discovered companies don't have loaded fundamentals
                market_cap_category=uni_company.market_cap_tier,
                analyst_consensus=b_analyst_consensus,
                bank_forecasts=b_bank_forecasts,
            )
            stored = await self.snapshots.save(
                SignalSnapshot(
                    ticker=ticker,
                    captured_at=datetime.now(UTC),
                    score=score_discounted.total,
                    components=score_discounted.components,
                    trend_id=trend.id,
                    share_price=None,
                    thesis="; ".join(why_now),
                    confidence=opportunity.confidence,
                    evidence=[item.to_dict() for item in evidence],
                    beneficiary_level=exposure.level.value,
                    trend_score=trend.score,
                    why_now=tuple(why_now),
                    catalysts=tuple(opportunity.catalysts),
                    risks=tuple(opportunity.risks),
                    is_new_discovery=is_new,
                    discovery_chain=chain.to_dict(),
                    score_velocity=velocity,
                    analyst_consensus_target=b_analyst_consensus.mean_target if b_analyst_consensus else None,
                    analyst_consensus_rating=b_analyst_consensus.rating if b_analyst_consensus else None,
                    analyst_expected_upside=None,
                    analyst_count=b_analyst_consensus.analyst_count if b_analyst_consensus else None,
                )
            )
            processed_tickers.add(ticker)
            opportunities.append({**opportunity.to_dict(), "snapshotStored": stored})

        # ── Step 7: Sort and filter ────────────────────────────────────────
        opportunities.sort(key=lambda item: item["intelligenceScore"]["total"], reverse=True)
        await self.snapshots.save_research_graph(trends, opportunities)

        query = (search or "").strip().lower()
        filtered = [
            item for item in opportunities
            if item["intelligenceScore"]["total"] >= minimum_score
            and (not trend_id or item["trend"]["id"] == trend_id)
            and (not beneficiary_level or item["exposure"]["level"] == beneficiary_level)
            and (not discovery_only or item["isNewDiscovery"])
            and (score_velocity_min is None or item["scoreVelocity"] >= score_velocity_min)
            and (not query or query in item["ticker"].lower() or query in item["company"].lower())
        ]

        return {
            "trends": [trend.to_dict() for trend in trends],
            "opportunities": filtered[offset: offset + limit],
            "pagination": {"offset": offset, "limit": limit, "total": len(filtered)},
            "pipelineStats": {
                "universeSize": universe_size,
                "candidateCount": candidate_count,
                "deepAnalysisCount": deep_count,
                "opportunityCount": len(opportunities),
                "newDiscoveryCount": sum(1 for item in opportunities if item["isNewDiscovery"]),
                "activeTrends": len(trends),
            },
            "updatedAt": datetime.now(UTC).isoformat(),
        }


class GetTrends:
    def __init__(self, data_source: IntelligenceDataSource) -> None:
        self.data_source = data_source

    async def execute(
        self,
        symbols: list[str] | None = None,  # ignored — universe is used
    ) -> dict:
        # Load from full universe (batch of top 40 for trend detection speed)
        tickers = list(UNIVERSE_TICKERS[:40])
        companies_raw = await asyncio.gather(
            *(_load_with_fallback(data_source=self.data_source, ticker=ticker) for ticker in tickers),
        )
        companies = [c for c in companies_raw if c is not None]
        trends = detect_trends(
            [
                {
                    "ticker": c.ticker,
                    "industry": c.industry,
                    "texts": c.texts,
                    "dates": c.source_dates,
                    "news": c.news,
                    "has_filing_text": c.has_filing_text,
                }
                for c in companies
            ]
        )
        return {"items": [trend.to_dict() for trend in trends]}
