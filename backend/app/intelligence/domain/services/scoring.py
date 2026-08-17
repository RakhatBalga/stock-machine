from dataclasses import dataclass

from app.intelligence.domain.entities import IntelligenceScore

DISCOVERY_WEIGHTS = {
    "trendExposure": 0.50,
    "managementSignals": 0.30,
    "fundamentalAcceleration": 0.20,
}

INVESTMENT_WEIGHTS = {
    "valuation": 0.30,
    "fundamentalAcceleration": 0.25,
    "marketMomentum": 0.20,
    "managementSignals": 0.15,
    "insiderActivity": 0.10,
}


def clamp(value: float, low: float = 0, high: float = 100) -> float:
    return max(low, min(high, value))


@dataclass(frozen=True)
class IntelligenceScoringService:
    discovery_weights: dict[str, float]
    investment_weights: dict[str, float]

    def calculate(self, components: dict[str, float]) -> IntelligenceScore:
        all_keys = set(self.discovery_weights) | set(self.investment_weights)
        normalized = {key: round(clamp(components.get(key, 50)), 1) for key in all_keys}
        
        discovery_total = sum(normalized[key] * weight for key, weight in self.discovery_weights.items())
        investment_total = sum(normalized[key] * weight for key, weight in self.investment_weights.items())
        
        total = (discovery_total + investment_total) / 2.0
        
        weights_combined = {
            "discovery": self.discovery_weights,
            "investment": self.investment_weights
        }
        
        return IntelligenceScore(
            total=round(total, 1),
            discovery=round(discovery_total, 1),
            investment=round(investment_total, 1),
            components=normalized,
            weights=weights_combined
        )


DEFAULT_SCORING_SERVICE = IntelligenceScoringService(DISCOVERY_WEIGHTS, INVESTMENT_WEIGHTS)
