from itertools import pairwise

from app.intelligence.domain.entities import FundamentalAcceleration, SecReportComparison


def percent_change(current: float | None, previous: float | None) -> float | None:
    if current is None or previous in {None, 0}:
        return None
    return round((current - previous) / abs(previous) * 100, 1)


def _direction(current: float | None, previous: float | None) -> str:
    change = percent_change(current, previous)
    if change is None:
        return "unavailable"
    if change > 3:
        return "improving"
    if change < -3:
        return "deteriorating"
    return "stable"


def calculate_acceleration(quarters: list[dict], annuals: list[dict]) -> FundamentalAcceleration:
    points = list(reversed(quarters[:12])) if len(quarters) >= 2 else annuals
    revenue_growth = []
    if quarters:
        by_period = {(item.get("fiscalYear"), item.get("period")): item for item in quarters}
        for current in points:
            prior = by_period.get(((current.get("fiscalYear") or 0) - 1, current.get("period")))
            change = percent_change(current.get("revenue"), prior.get("revenue") if prior else None)
            if change is not None:
                revenue_growth.append(change)
    else:
        for previous, current in pairwise(points):
            change = percent_change(current.get("revenue"), previous.get("revenue"))
            if change is not None:
                revenue_growth.append(change)
    revenue_growth = revenue_growth[-3:]
    revenue_acceleration = round(revenue_growth[-1] - revenue_growth[-2], 1) if len(revenue_growth) >= 2 else 0
    latest = points[-1] if points else {}
    previous = points[-2] if len(points) > 1 else {}
    
    def get_margin(period: dict) -> float | None:
        rev, inc = period.get("revenue"), period.get("netIncome")
        return (inc / rev * 100) if rev and inc else None
        
    margin_expansion = 0.0
    lm, pm = get_margin(latest), get_margin(previous)
    if lm is not None and pm is not None:
        margin_expansion = lm - pm
        
    composite_acceleration = revenue_acceleration + (margin_expansion * 0.5)

    if composite_acceleration > 4 or (revenue_acceleration > 2 and margin_expansion > 2):
        signal = "accelerating"
    elif composite_acceleration < -4 or (revenue_acceleration < -2 and margin_expansion < -2):
        signal = "decelerating"
    else:
        signal = "stable"
        
    acceleration_value = composite_acceleration
    return FundamentalAcceleration(
        revenue_growth=revenue_growth,
        revenue_acceleration=acceleration_value,
        net_income_direction=_direction(latest.get("netIncome"), previous.get("netIncome")),
        cash_direction=_direction(latest.get("cash"), previous.get("cash")),
        signal=signal,
    )


def compare_sec_reports(quarters: list[dict]) -> SecReportComparison:
    latest = quarters[0] if quarters else {}
    previous = quarters[1] if len(quarters) > 1 else {}
    revenue_change = percent_change(latest.get("revenue"), previous.get("revenue"))
    income_change = percent_change(latest.get("netIncome"), previous.get("netIncome"))
    cash_change = percent_change(latest.get("cash"), previous.get("cash"))
    return SecReportComparison(
        latest_period=f"{latest.get('period', '')} {latest.get('fiscalYear', '')}".strip() or None,
        previous_period=f"{previous.get('period', '')} {previous.get('fiscalYear', '')}".strip() or None,
        revenue_change=revenue_change,
        net_income_change=income_change,
        assets_change=percent_change(latest.get("assets"), previous.get("assets")),
        cash_change=cash_change,
        operating_cash_flow_change=percent_change(
            latest.get("operatingCashFlow"), previous.get("operatingCashFlow")
        ),
        guidance_change="not_extracted",
        demand_signal="accelerating" if (revenue_change or 0) > 5 else "stable",
        capex_direction="not_extracted",
        backlog_direction="not_extracted",
        margin_signal="improving" if (income_change or 0) > (revenue_change or 0) else "stable",
        management_tone="not_extracted",
        filing_url=latest.get("filingUrl"),
    )
