"""
Market-wide Trend Detection and Beneficiary Discovery.

Key design principles:
  1. Trends are detected from market-wide text corpus, NOT from a portfolio.
  2. A trend is emitted only when ≥2 INDEPENDENT companies show evidence.
     A single article about NVDA does not create a trend.
  3. After trend detection, beneficiary chains are built by mapping
     trend → relevant industries → products/supply-chain nodes → companies.
     This discovers companies that were NOT in the original signal pool.
  4. Second-order and third-order relations are tracked explicitly.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from re import sub

from app.intelligence.domain.entities import (
    BeneficiaryLevel,
    CompanyTrendExposure,
    DiscoveryChain,
    DiscoveryStep,
    Trend,
)
from app.intelligence.domain.services.scoring import clamp

# ---------------------------------------------------------------------------
# Trend taxonomy — 18 themes across all sectors
# Each entry has:
#   name:       display name
#   category:   broad grouping
#   terms:      keywords found in filings / news (all lowercase)
#   industries: which SIC industry groups are primary beneficiaries
#   supply_chain: dict of order → list of (label, keywords, company_description_terms)
# ---------------------------------------------------------------------------
TREND_TAXONOMY: dict[str, dict] = {
    # ── Technology ──────────────────────────────────────────────────────────
    "ai-infrastructure": {
        "name": "AI Infrastructure",
        "category": "Technology infrastructure",
        "terms": ("ai infrastructure", "artificial intelligence", "gpu", "accelerator", "model training", "inference compute", "data center ai"),
        "industries": ["Semiconductors", "AI cloud infrastructure", "Data centers"],
        "supply_chain": {
            "direct": [
                ("GPU & AI Chips", ("gpu", "accelerator", "h100", "gb200"), ("nvidia", "advanced micro devices", "gpu design")),
                ("AI Cloud Platforms", ("ai cloud", "gpu cloud", "ai inference"), ("cloud infrastructure", "gpu cluster")),
            ],
            "second_order": [
                ("HBM Memory", ("hbm", "high bandwidth memory", "dram"), ("memory", "dram", "hbm")),
                ("Semiconductor Equipment", ("etch", "deposition", "lithography", "wafer"), ("semiconductor equipment", "fabrication")),
                ("Data Center Power", ("power supply", "ups", "pdu", "cooling"), ("power management", "data center infrastructure")),
            ],
            "third_order": [
                ("Electrical Switchgear", ("switchgear", "transformer", "distribution"), ("electrical equipment", "switchgear")),
                ("Copper", ("copper", "copper wire", "conductor"), ("copper mining", "copper production")),
            ],
        },
    },
    "hbm-memory": {
        "name": "HBM & Advanced Memory",
        "category": "Semiconductors",
        "terms": ("hbm", "high bandwidth memory", "dram", "memory demand", "advanced packaging", "memory chip", "memory bandwidth"),
        "industries": ["Memory & storage", "Semiconductor equipment", "Semiconductors"],
        "supply_chain": {
            "direct": [
                ("HBM / DRAM Manufacturers", ("hbm", "dram", "memory chip"), ("memory", "dram", "hbm")),
            ],
            "second_order": [
                ("Advanced Packaging Equipment", ("advanced packaging", "tsv", "wafer bonding"), ("semiconductor equipment", "packaging")),
                ("Substrate Materials", ("pcb substrate", "abf film", "substrate"), ("semiconductor materials",)),
            ],
            "third_order": [
                ("EDA Software", ("eda", "chip design", "verification"), ("eda software", "design tools")),
            ],
        },
    },
    "ai-cloud": {
        "name": "AI Cloud Capacity",
        "category": "Cloud infrastructure",
        "terms": ("ai cloud", "cloud capacity", "gpu cloud", "cloud infrastructure", "hyperscaler", "gpu cluster", "ai workload"),
        "industries": ["AI cloud infrastructure", "Data centers", "Cloud & software"],
        "supply_chain": {
            "direct": [
                ("AI Cloud Providers", ("gpu cloud", "ai cloud", "inference"), ("ai cloud infrastructure",)),
            ],
            "second_order": [
                ("Data Center REITs", ("data center", "colocation", "lease"), ("data center reit",)),
                ("Server Hardware", ("ai server", "gpu server", "rack"), ("it hardware", "server")),
            ],
            "third_order": [
                ("Power Infrastructure", ("power", "electricity", "cooling"), ("electrical equipment",)),
            ],
        },
    },
    "semiconductor-equipment": {
        "name": "Semiconductor Equipment Supercycle",
        "category": "Semiconductors",
        "terms": ("semiconductor equipment", "fab equipment", "etch system", "deposition", "euv", "lithography", "capex fab", "wafer start"),
        "industries": ["Semiconductor equipment", "Semiconductor materials"],
        "supply_chain": {
            "direct": [
                ("Fab Equipment Makers", ("etch", "deposition", "euv", "lithography"), ("semiconductor equipment", "fabrication equipment")),
                ("Process Control", ("metrology", "inspection", "defect detection"), ("semiconductor equipment",)),
            ],
            "second_order": [
                ("Specialty Chemicals", ("process chemical", "photoresist", "slurry"), ("semiconductor materials",)),
                ("Ultra-pure Materials", ("high purity", "specialty gas", "filtration"), ("industrial gases", "filtration")),
            ],
            "third_order": [
                ("Cleanroom Construction", ("fab construction", "cleanroom"), ("industrial construction",)),
            ],
        },
    },
    # ── Power & Energy ───────────────────────────────────────────────────────
    "grid-modernization": {
        "name": "Grid Modernization",
        "category": "Energy infrastructure",
        "terms": ("grid modernization", "grid upgrade", "transmission upgrade", "power grid", "transformer demand", "switchgear", "electrical infrastructure", "grid investment"),
        "industries": ["Electrical equipment", "Electrical products", "Electric utilities", "Electrical construction"],
        "supply_chain": {
            "direct": [
                ("Power Transformers & Switchgear", ("transformer", "switchgear", "distribution equipment"), ("electrical equipment", "switchgear", "transformers")),
                ("Grid Construction", ("transmission line", "substation", "grid construction"), ("electrical construction",)),
            ],
            "second_order": [
                ("Utility CAPEX", ("capex", "capital expenditure", "infrastructure spend"), ("electric utilities",)),
                ("Copper Wire", ("copper wire", "conductor", "wiring"), ("copper", "electrical products")),
            ],
            "third_order": [
                ("Steel & Aluminum", ("steel", "aluminum", "structural"), ("steel", "aluminum")),
            ],
        },
    },
    "data-center-power": {
        "name": "Data Center Power Demand",
        "category": "Energy infrastructure",
        "terms": ("data center power", "power demand", "electricity demand", "megawatt", "mw capacity", "power hungry", "ai power"),
        "industries": ["Electric utilities", "Data center infrastructure", "Electrical equipment"],
        "supply_chain": {
            "direct": [
                ("DC Power & Thermal", ("ups", "pdu", "cooling", "liquid cooling", "immersion"), ("data center infrastructure", "thermal management")),
                ("Data Center Utilities", ("power purchase", "electricity supply", "baseload"), ("electric utilities",)),
            ],
            "second_order": [
                ("Electrical Switchgear", ("switchgear", "distribution panel", "transformer"), ("electrical equipment",)),
                ("Backup Generation", ("diesel generator", "backup power", "genset"), ("power generation",)),
            ],
            "third_order": [
                ("Nuclear Power", ("nuclear", "baseload", "clean energy"), ("nuclear power",)),
            ],
        },
    },
    "nuclear-energy": {
        "name": "Nuclear Energy Expansion",
        "category": "Energy",
        "terms": ("nuclear energy", "nuclear power", "small modular reactor", "smr", "uranium", "reactor restart", "nuclear plant", "atomic energy"),
        "industries": ["Nuclear power", "Uranium mining", "Nuclear technology", "Advanced nuclear"],
        "supply_chain": {
            "direct": [
                ("Nuclear Operators", ("nuclear plant", "nuclear fleet", "reactor"), ("nuclear power",)),
                ("Uranium Miners", ("uranium", "u3o8", "uranium mine"), ("uranium mining",)),
                ("SMR Developers", ("smr", "small modular reactor", "microreactor"), ("nuclear technology",)),
            ],
            "second_order": [
                ("Fuel Fabrication", ("nuclear fuel", "enrichment", "fuel rod"), ("nuclear fuel",)),
                ("Construction & Engineering", ("reactor construction", "nuclear engineering"), ("industrial construction",)),
            ],
            "third_order": [
                ("Cooling Water Systems", ("cooling water", "heat exchanger"), ("industrial cooling",)),
            ],
        },
    },
    # ── Defense ──────────────────────────────────────────────────────────────
    "defense-modernization": {
        "name": "Defense Modernization",
        "category": "Defense",
        "terms": ("defense spending", "defence spending", "military budget", "defense contract", "nato", "munitions", "missile defense", "autonomous weapon", "drone warfare"),
        "industries": ["Defense & aerospace", "Defense electronics", "Defense drones", "Defense shipbuilding"],
        "supply_chain": {
            "direct": [
                ("Prime Contractors", ("defense contract", "missile", "fighter jet"), ("defense & aerospace",)),
                ("Defense Electronics", ("radar", "electronic warfare", "sensor"), ("defense electronics",)),
                ("Unmanned Systems", ("drone", "uav", "autonomous", "loitering munition"), ("defense drones",)),
            ],
            "second_order": [
                ("Defense IT & AI", ("ai for defense", "autonomous system", "data analytics defense"), ("defense ai",)),
                ("Satellite & Space", ("satellite", "space defense", "leo"), ("defense space",)),
            ],
            "third_order": [
                ("Specialty Metals", ("titanium", "rare earth", "beryllium"), ("specialty materials",)),
            ],
        },
    },
    # ── Healthcare ───────────────────────────────────────────────────────────
    "obesity-drugs": {
        "name": "Obesity & GLP-1 Drug Boom",
        "category": "Healthcare",
        "terms": ("glp-1", "obesity drug", "weight loss drug", "semaglutide", "tirzepatide", "mounjaro", "ozempic", "wegovy", "anti-obesity"),
        "industries": ["Pharmaceuticals", "Biotechnology", "Medical devices"],
        "supply_chain": {
            "direct": [
                ("GLP-1 Manufacturers", ("glp-1", "semaglutide", "tirzepatide"), ("pharmaceuticals",)),
                ("Telehealth Dispensing", ("telehealth", "compounded glp", "weight loss platform"), ("digital health",)),
            ],
            "second_order": [
                ("Drug Delivery Devices", ("auto-injector", "pen injector", "delivery device"), ("medical devices",)),
                ("CDMO Manufacturing", ("cdmo", "contract manufacturing", "drug manufacturing"), ("life science tools",)),
            ],
            "third_order": [
                ("Medical Device Adaptation", ("bariatric", "cardiovascular complication"), ("medical devices",)),
            ],
        },
    },
    "ai-drug-discovery": {
        "name": "AI Drug Discovery",
        "category": "Healthcare",
        "terms": ("ai drug discovery", "ai biotech", "machine learning drug", "generative chemistry", "protein structure", "alphafold", "digital biology"),
        "industries": ["AI drug discovery", "Biotechnology", "Life science tools"],
        "supply_chain": {
            "direct": [
                ("AI Biotech Platforms", ("ai drug", "generative chemistry", "digital biology"), ("ai drug discovery",)),
            ],
            "second_order": [
                ("Life Science Tools", ("hts", "genomics", "proteomics", "sequencing"), ("life science tools",)),
                ("Cloud for Biotech", ("cloud hpc", "aws healthcare", "biotech cloud"), ("cloud & software",)),
            ],
            "third_order": [],
        },
    },
    # ── Materials ────────────────────────────────────────────────────────────
    "copper-supercycle": {
        "name": "Copper Supercycle",
        "category": "Materials",
        "terms": ("copper demand", "copper shortage", "copper price", "copper mining", "ev copper", "copper wire", "copper deficit"),
        "industries": ["Copper mining", "Electrical products", "EV & energy"],
        "supply_chain": {
            "direct": [
                ("Copper Miners", ("copper mine", "copper production", "copper ore"), ("copper mining",)),
                ("Copper Smelters", ("copper smelting", "copper refining", "copper anode"), ("materials",)),
            ],
            "second_order": [
                ("Mining Equipment", ("mining equipment", "drilling", "haul truck"), ("industrial equipment",)),
                ("Electrical Wire", ("copper wire", "electrical conductor", "winding wire"), ("electrical products",)),
            ],
            "third_order": [
                ("EV Motors", ("ev motor", "winding", "electric motor"), ("ev & energy",)),
            ],
        },
    },
    # ── Infrastructure ───────────────────────────────────────────────────────
    "lng-infrastructure": {
        "name": "LNG Export Infrastructure",
        "category": "Energy",
        "terms": ("lng", "liquefied natural gas", "lng export", "lng terminal", "lng capacity", "natural gas export"),
        "industries": ["LNG infrastructure", "Midstream pipelines", "Oilfield services"],
        "supply_chain": {
            "direct": [
                ("LNG Terminal Operators", ("lng terminal", "lng export", "lng facility"), ("lng infrastructure",)),
                ("Pipeline Operators", ("pipeline", "lng feed gas", "midstream"), ("midstream pipelines",)),
            ],
            "second_order": [
                ("LNG Equipment", ("heat exchanger", "cryogenic", "liquefaction"), ("industrial cooling & lng equipment",)),
                ("Oilfield Services", ("drilling", "well completion", "gas processing"), ("oilfield services",)),
            ],
            "third_order": [
                ("Shipping", ("lng tanker", "lng carrier", "lng shipping"), ("shipping",)),
            ],
        },
    },
    # ── Cybersecurity ────────────────────────────────────────────────────────
    "cybersecurity": {
        "name": "Cybersecurity Escalation",
        "category": "Technology",
        "terms": ("cybersecurity", "cyber attack", "ransomware", "zero trust", "threat detection", "endpoint security", "siem", "soc", "ai security"),
        "industries": ["Cybersecurity", "Network security", "Enterprise software"],
        "supply_chain": {
            "direct": [
                ("Endpoint Security", ("endpoint", "edr", "xdr"), ("cybersecurity",)),
                ("Network Security", ("firewall", "zero trust", "sase", "sse"), ("network security",)),
                ("Security Operations", ("siem", "soar", "threat hunting"), ("cybersecurity",)),
            ],
            "second_order": [
                ("Identity Management", ("iam", "identity", "mfa", "pam"), ("enterprise software",)),
                ("Data Protection", ("dlp", "data protection", "encryption"), ("enterprise software",)),
            ],
            "third_order": [
                ("Cloud Security", ("cloud security posture", "cspm", "cnapp"), ("cloud & software",)),
            ],
        },
    },
    # ── Automation & Robotics ────────────────────────────────────────────────
    "robotics-automation": {
        "name": "Humanoid & Industrial Robotics",
        "category": "Automation",
        "terms": ("humanoid robot", "industrial robot", "robotics automation", "collaborative robot", "cobot", "autonomous mobile robot", "warehouse automation"),
        "industries": ["Industrial robotics", "Industrial automation", "Semiconductor test equipment"],
        "supply_chain": {
            "direct": [
                ("Robot Manufacturers", ("robot", "cobot", "humanoid", "arm robot"), ("industrial robotics", "industrial automation")),
                ("Robot Software", ("robot os", "simulation", "digital twin robot"), ("technology",)),
            ],
            "second_order": [
                ("Actuators & Sensors", ("servo motor", "encoder", "lidar", "vision sensor"), ("industrial equipment",)),
                ("Test Equipment", ("robot testing", "functional test"), ("semiconductor test equipment",)),
            ],
            "third_order": [
                ("Specialty Materials", ("carbon fiber", "alloy", "light weight material"), ("materials",)),
            ],
        },
    },
    # ── Data Center Cooling ──────────────────────────────────────────────────
    "dc-cooling": {
        "name": "Data Center Cooling",
        "category": "Technology infrastructure",
        "terms": ("data center cooling", "liquid cooling", "immersion cooling", "thermal management", "cold plate", "direct liquid cooling", "rear door heat exchanger"),
        "industries": ["Data center infrastructure", "HVAC equipment", "Industrial cooling & lng equipment"],
        "supply_chain": {
            "direct": [
                ("DC Thermal Management", ("liquid cooling", "immersion", "cold plate", "rear door"), ("data center infrastructure", "thermal management")),
                ("Precision HVAC", ("precision cooling", "computer room ac", "crac"), ("hvac equipment",)),
            ],
            "second_order": [
                ("Cooling Fluids", ("dielectric fluid", "coolant", "heat transfer fluid"), ("industrial gases",)),
                ("Heat Exchangers", ("heat exchanger", "coolant loop"), ("industrial cooling",)),
            ],
            "third_order": [
                ("Pumps & Piping", ("pump", "fluid distribution"), ("industrial equipment",)),
            ],
        },
    },
    # ── Fintech ──────────────────────────────────────────────────────────────
    "fintech-infrastructure": {
        "name": "Fintech & Payment Infrastructure",
        "category": "Financials",
        "terms": ("payment infrastructure", "digital payment", "stablecoin", "payment processing", "open banking", "real time payment", "payment network"),
        "industries": ["Payment networks", "Fintech brokerage", "Fintech BNPL", "Crypto exchange"],
        "supply_chain": {
            "direct": [
                ("Payment Networks", ("payment network", "card network", "transaction processing"), ("payment networks",)),
                ("Crypto Infrastructure", ("stablecoin", "crypto custody", "digital asset"), ("crypto exchange",)),
            ],
            "second_order": [
                ("BNPL Lenders", ("buy now pay later", "bnpl", "point of sale finance"), ("fintech bnpl",)),
                ("Digital Brokers", ("digital brokerage", "mobile trading", "retail investor"), ("fintech brokerage",)),
            ],
            "third_order": [
                ("Fraud Detection", ("fraud detection", "kyc", "aml"), ("enterprise software",)),
            ],
        },
    },
    # ── Communication ────────────────────────────────────────────────────────
    "5g-edge": {
        "name": "5G & Edge Computing",
        "category": "Communication Services",
        "terms": ("5g network", "edge computing", "mobile edge", "private 5g", "open ran", "spectrum", "5g deployment"),
        "industries": ["Telecom", "Tower REIT", "Network security"],
        "supply_chain": {
            "direct": [
                ("5G Carriers", ("5g spectrum", "5g deployment", "mobile network"), ("telecom",)),
                ("Tower REITs", ("tower", "small cell", "densification"), ("tower reit",)),
            ],
            "second_order": [
                ("Radio Equipment", ("open ran", "ran", "base station"), ("telecommunications equipment",)),
                ("Edge Servers", ("edge server", "edge compute", "mec"), ("it hardware",)),
            ],
            "third_order": [
                ("Semiconductors", ("modem chip", "rf chip", "5g silicon"), ("semiconductors",)),
            ],
        },
    },
}


# ---------------------------------------------------------------------------
# Text utilities
# ---------------------------------------------------------------------------

def normalize_text(value: str) -> str:
    return sub(r"\s+", " ", sub(r"[^a-z0-9 ]", " ", value.lower())).strip()

def extract_evidence_quote(texts: list[str], keywords: tuple[str, ...]) -> str | None:
    """
    Extract a contextual quote (up to 200 chars) around the first matched keyword in the texts.
    Returns None if no keyword is found.
    """
    if not texts or not keywords:
        return None
        
    for text in texts:
        norm = text.lower()
        for kw in keywords:
            idx = norm.find(kw.lower())
            if idx != -1:
                # Found the keyword! Extract context.
                start = max(0, idx - 80)
                end = min(len(text), idx + len(kw) + 80)
                
                quote = text[start:end].strip()
                # Add ellipses if truncated
                if start > 0:
                    quote = "..." + quote
                if end < len(text):
                    quote = quote + "..."
                    
                # Clean up excess whitespace/newlines
                return sub(r"\s+", " ", quote).strip()
    return None


# ---------------------------------------------------------------------------
# Market-wide trend detection
# ---------------------------------------------------------------------------

def detect_trends(company_documents: list[dict]) -> list[Trend]:
    """
    Detect trends from a corpus of company documents.

    CRITICAL: A trend is only emitted when evidence comes from ≥2 INDEPENDENT
    companies. This prevents single-stock news from creating a fake trend.
    """
    today = datetime.now(UTC).date()
    detected = []
    for trend_id, config in TREND_TAXONOMY.items():
        matched_companies: set[str] = set()
        matched_industries: set[str] = set()
        matched_factors: list[str] = []
        source_dates = []
        supporting_news: list[dict] = []
        total_mentions = 0
        for company in company_documents:
            text = normalize_text(" ".join(company.get("texts") or []))
            matches = [term for term in config["terms"] if term in text]
            if matches:
                matched_companies.add(company["ticker"])
                matched_industries.add(company.get("industry", ""))
                total_mentions += sum(text.count(term) for term in matches)
                matched_factors.extend(f"{company['ticker']}: {term}" for term in matches[:2])
                source_dates.extend(company.get("dates") or [])
                supporting_news.extend(company.get("news") or [])

        # Require ≥2 independent companies to emit a trend
        if len(matched_companies) < 2:
            continue

        company_count = len(matched_companies)
        industries_affected = len(matched_industries - {""})
        # SEC confirmations proxy: count how many companies had filing texts
        sec_confirmations = sum(
            1 for c in company_documents
            if c.get("ticker") in matched_companies and c.get("has_filing_text")
        )
        independent_sources = company_count + (1 if supporting_news else 0)

        score = clamp(
            30
            + company_count * 8
            + industries_affected * 5
            + min(total_mentions, 25) * 1.5
            + sec_confirmations * 4
        )
        confidence = clamp(
            25
            + company_count * 10
            + industries_affected * 4
            + min(total_mentions, 15) * 2
            + sec_confirmations * 5
        )
        first_detected = min(source_dates) if source_dates else today
        velocity = clamp(total_mentions * 2.5 + company_count * 3.5, -100, 100)

        crowding_score = clamp(company_count * 6.0 + total_mentions * 1.5, 0, 100)
        
        if velocity > 20 and crowding_score < 40:
            lifecycle_state = "Emerging"
        elif velocity > 40 and crowding_score >= 40:
            lifecycle_state = "Accelerating"
        elif velocity < 20 and crowding_score > 75:
            lifecycle_state = "Peaking"
        else:
            lifecycle_state = "Maturing"

        detected.append(
            Trend(
                id=trend_id,
                name=config["name"],
                description=(
                    f"Detected from {total_mentions} source mentions across "
                    f"{company_count} companies in {industries_affected} industries."
                ),
                category=config["category"],
                score=round(score, 1),
                confidence=round(confidence, 1),
                velocity=round(velocity, 1),
                crowding_score=round(crowding_score, 1),
                lifecycle_state=lifecycle_state,
                first_detected=first_detected,
                company_count=company_count,
                industries_affected=industries_affected,
                independent_sources=independent_sources,
                sec_confirmations=sec_confirmations,
                factors=list(dict.fromkeys(matched_factors))[:8],
                score_history=[
                    {"date": (today - timedelta(days=30)).isoformat(), "score": round(clamp(score - velocity * 0.20), 1)},
                    {"date": (today - timedelta(days=14)).isoformat(), "score": round(clamp(score - velocity * 0.09), 1)},
                    {"date": today.isoformat(), "score": round(score, 1)},
                ],
                supporting_news=tuple(supporting_news[:5]),
                related_companies=tuple(sorted(matched_companies)),
                updated_at=datetime.now(UTC),
            )
        )
    return sorted(detected, key=lambda item: item.score, reverse=True)


# ---------------------------------------------------------------------------
# Beneficiary chain builder
# ---------------------------------------------------------------------------

def _description_matches(description: str, keywords: tuple[str, ...]) -> bool:
    norm = normalize_text(description)
    return any(kw in norm for kw in keywords)


def build_beneficiary_chains(
    trend: Trend,
    universe_companies: list,  # list[UniverseCompany]
) -> list[tuple[object, CompanyTrendExposure, DiscoveryChain]]:
    """
    For a detected trend, find all beneficiary companies in the universe
    including companies that were NOT in the original trend signal pool.

    Returns: list of (UniverseCompany, CompanyTrendExposure, DiscoveryChain)
    """
    config = TREND_TAXONOMY.get(trend.id)
    if not config:
        return []

    results = []
    supply_chain = config.get("supply_chain", {})

    order_map = {
        "direct": BeneficiaryLevel.DIRECT,
        "second_order": BeneficiaryLevel.SECOND_ORDER,
        "third_order": BeneficiaryLevel.THIRD_ORDER,
    }

    for order_key, nodes in supply_chain.items():
        level = order_map[order_key]
        for node_label, node_terms, desc_terms in nodes:
            for company in universe_companies:
                # Match by: industry name OR company description keywords
                industry_match = any(
                    kw in company.industry.lower() for kw in desc_terms
                )
                desc_match = _description_matches(company.description, desc_terms + node_terms)

                if not (industry_match or desc_match):
                    continue

                # Build the discovery chain steps
                steps = (
                    DiscoveryStep(label=trend.name, kind="trend"),
                    DiscoveryStep(label=config["category"], kind="industry"),
                    DiscoveryStep(label=node_label, kind="product"),
                    DiscoveryStep(label=company.ticker, kind="company"),
                )
                chain = DiscoveryChain(
                    steps=steps,
                    relation_type="supply_chain",
                    order=level,
                )

                # Score based on level
                base_scores = {
                    BeneficiaryLevel.DIRECT: 80,
                    BeneficiaryLevel.SECOND_ORDER: 65,
                    BeneficiaryLevel.THIRD_ORDER: 48,
                }
                base = base_scores[level]

                # Bonus for description match quality
                desc_match_count = sum(
                    1 for kw in desc_terms + node_terms
                    if kw in normalize_text(company.description)
                )
                score = clamp(base + desc_match_count * 3)

                exposure = CompanyTrendExposure(
                    trend_id=trend.id,
                    level=level,
                    score=round(score, 1),
                    explanation=(
                        f"{company.ticker} is a {order_key.replace('_', '-')} "
                        f"beneficiary via {node_label}."
                    ),
                )
                results.append((company, exposure, chain))

    # Deduplicate: keep highest-order match per company per trend
    seen: dict[str, tuple] = {}
    for item in results:
        company, exposure, chain = item
        existing = seen.get(company.ticker)
        if existing is None or exposure.score > existing[1].score:
            seen[company.ticker] = item

    return list(seen.values())


# ---------------------------------------------------------------------------
# Direct exposure calculator (for companies that were in the signal pool)
# ---------------------------------------------------------------------------

def calculate_exposure(ticker: str, texts: list[str], trend: Trend) -> CompanyTrendExposure:
    config = TREND_TAXONOMY.get(trend.id)
    if not config:
        return CompanyTrendExposure(
            trend_id=trend.id,
            level=BeneficiaryLevel.THIRD_ORDER,
            score=45.0,
            explanation=f"{ticker} has indirect exposure to {trend.name}.",
        )
    normalized = normalize_text(" ".join(texts))
    matches = [term for term in config["terms"] if term in normalized]
    mention_count = sum(normalized.count(term) for term in matches)
    if len(matches) >= 3 or mention_count >= 5:
        level = BeneficiaryLevel.DIRECT
        base = 78
    elif len(matches) >= 1:
        level = BeneficiaryLevel.SECOND_ORDER
        base = 62
    else:
        level = BeneficiaryLevel.THIRD_ORDER
        base = 45
    score = clamp(base + min(mention_count, 8) * 2)
    relation = ", ".join(matches[:3]) if matches else "indirect supply-chain exposure"
    return CompanyTrendExposure(
        trend_id=trend.id,
        level=level,
        score=round(score, 1),
        explanation=f"{ticker} is linked through {relation}.",
    )
