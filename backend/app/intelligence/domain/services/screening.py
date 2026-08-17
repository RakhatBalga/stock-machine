"""
Cheap quantitative screening layer.

Purpose: Rank the full Intelligence Universe (~350 companies) using only
numeric signals. No LLM calls. This reduces the candidate set from ~350
to ~80, of which only the top ~20 receive expensive deep analysis.

Pipeline:
  Universe (350)
     ↓  composite_screen_score
  Candidates (~80)
     ↓  deep analysis
  Opportunities (~10)
"""
from __future__ import annotations

from app.intelligence.domain.entities import ScreeningResult


def rank_candidates(
    results: list[ScreeningResult],
    limit: int = 80,
) -> list[ScreeningResult]:
    """
    Sort screening results by composite score and return top-N candidates.
    Companies with no data at all are deprioritised but not excluded.
    """
    return sorted(results, key=lambda r: r.composite_screen_score, reverse=True)[:limit]


def build_screening_result(
    ticker: str,
    market_cap_tier: str,
    *,
    momentum_1m: float | None = None,
    momentum_3m: float | None = None,
    momentum_6m: float | None = None,
    relative_strength: float | None = None,
    revenue_growth: float | None = None,
    revenue_acceleration: float | None = None,
    eps_surprise: float | None = None,
    unusual_volume: float | None = None,
    insider_net: float | None = None,
) -> ScreeningResult:
    """Factory to construct a ScreeningResult from raw signal values."""
    return ScreeningResult(
        ticker=ticker,
        market_cap_tier=market_cap_tier,
        momentum_1m=momentum_1m,
        momentum_3m=momentum_3m,
        momentum_6m=momentum_6m,
        relative_strength=relative_strength,
        revenue_growth=revenue_growth,
        revenue_acceleration=revenue_acceleration,
        eps_surprise=eps_surprise,
        unusual_volume=unusual_volume,
        insider_net=insider_net,
    )


def summarise_screening(
    all_results: list[ScreeningResult],
    candidates: list[ScreeningResult],
    deep_count: int,
) -> dict:
    """Return a pipeline stats summary for the overview page."""
    return {
        "universeSize": len(all_results),
        "candidateCount": len(candidates),
        "deepAnalysisCount": deep_count,
    }
