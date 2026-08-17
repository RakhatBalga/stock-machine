from datetime import date

from app.domain.entities import InsiderTrade, Signal, TradeType
from app.domain.signals import classify_insider_activity


def trade(owner: str, kind: TradeType, planned: bool = False) -> InsiderTrade:
    return InsiderTrade(owner, "Officer", date(2026, 8, 1), kind, 100, 10, 1_000, 1, planned, "https://sec.gov/example")

def test_three_distinct_sellers_are_a_cluster():
    result = classify_insider_activity([trade("A", TradeType.SELL), trade("B", TradeType.SELL), trade("C", TradeType.SELL)])
    assert {item.signal for item in result} == {Signal.CLUSTER_SELLING}

def test_plan_has_priority_and_buy_is_confidence_signal():
    result = classify_insider_activity([trade("A", TradeType.SELL, True), trade("B", TradeType.BUY)])
    assert [item.signal for item in result] == [Signal.PRE_PLANNED, Signal.CONFIDENCE]
