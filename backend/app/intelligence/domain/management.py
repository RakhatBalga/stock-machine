from enum import Enum
from typing import Protocol
from pydantic import BaseModel, Field

class SignalState(str, Enum):
    ACCELERATING = "accelerating"
    IMPROVING = "improving"
    STABLE = "stable"
    WEAKENING = "weakening"
    DECREASING = "decreasing"
    UNKNOWN = "unknown"


class ExtractedSignal(BaseModel):
    value: SignalState
    evidence: str | None = Field(default=None, description="Exact text excerpt supporting the value")


class ManagementAnalysis(BaseModel):
    demand: ExtractedSignal
    guidance: ExtractedSignal
    pricing: ExtractedSignal
    backlog: ExtractedSignal
    capex: ExtractedSignal
    margin_outlook: ExtractedSignal
    capacity: ExtractedSignal
    customer_demand: ExtractedSignal
    growth_drivers: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)


class ManagementAnalysisProvider(Protocol):
    async def analyze(self, current_text: str, previous_text: str | None = None) -> ManagementAnalysis:
        ...

    async def discover_trend_beneficiaries(self, trend_name: str, supply_chain_nodes: list[str]) -> list[str]:
        ...

def calculate_management_change_score(analysis: ManagementAnalysis) -> float:
    # 0 to 100 score based on extracting signals
    # Default is 50 (Neutral)
    score = 50.0
    
    weights = {
        "guidance": 15.0,
        "demand": 10.0,
        "margin_outlook": 10.0,
        "backlog": 5.0,
        "pricing": 5.0,
        "capex": 5.0,
        "customer_demand": 5.0,
    }
    
    def apply_signal(signal: ExtractedSignal, weight: float):
        nonlocal score
        if signal.value in {SignalState.ACCELERATING, SignalState.IMPROVING}:
            score += weight
        elif signal.value in {SignalState.DECREASING, SignalState.WEAKENING}:
            score -= weight

    apply_signal(analysis.guidance, weights["guidance"])
    apply_signal(analysis.demand, weights["demand"])
    apply_signal(analysis.margin_outlook, weights["margin_outlook"])
    apply_signal(analysis.backlog, weights["backlog"])
    apply_signal(analysis.pricing, weights["pricing"])
    apply_signal(analysis.capex, weights["capex"])
    apply_signal(analysis.customer_demand, weights["customer_demand"])
    
    # Penalize for each risk
    score -= min(len(analysis.risks) * 2.0, 10.0)
    
    # Reward for growth drivers
    score += min(len(analysis.growth_drivers) * 2.0, 10.0)
    
    return max(0.0, min(100.0, score))
