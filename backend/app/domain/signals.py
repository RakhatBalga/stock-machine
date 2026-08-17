from dataclasses import replace

from .entities import InsiderTrade, Signal, TradeType


def classify_insider_activity(trades: list[InsiderTrade]) -> list[InsiderTrade]:
    """Transparent MVP rules. These labels describe filing patterns, not insider intent."""
    distinct_sellers = {trade.owner for trade in trades if trade.type is TradeType.SELL}
    cluster = len(distinct_sellers) >= 3
    result = []
    for trade in trades:
        if trade.type is TradeType.BUY:
            signal = Signal.CONFIDENCE
        elif trade.planned:
            signal = Signal.PRE_PLANNED
        elif cluster:
            signal = Signal.CLUSTER_SELLING
        else:
            signal = Signal.ROUTINE_SALE
        result.append(replace(trade, signal=signal))
    return result
