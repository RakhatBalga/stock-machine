from app.intelligence.domain.management import (
    ManagementAnalysis,
    ManagementAnalysisProvider,
    ExtractedSignal,
    SignalState,
)

class MockProvider(ManagementAnalysisProvider):
    async def analyze(self, current_text: str, previous_text: str | None = None) -> ManagementAnalysis:
        if "timeout" in current_text:
            raise TimeoutError("Mock timeout")
        if "invalid" in current_text:
            raise ValueError("Mock invalid output")
        
        return ManagementAnalysis(
            demand=ExtractedSignal(value=SignalState.ACCELERATING, evidence="Mock demand evidence"),
            guidance=ExtractedSignal(value=SignalState.IMPROVING, evidence="Mock guidance evidence"),
            pricing=ExtractedSignal(value=SignalState.STABLE, evidence="Mock pricing evidence"),
            backlog=ExtractedSignal(value=SignalState.UNKNOWN, evidence=None),
            capex=ExtractedSignal(value=SignalState.UNKNOWN, evidence=None),
            margin_outlook=ExtractedSignal(value=SignalState.IMPROVING, evidence="Mock margin evidence"),
            capacity=ExtractedSignal(value=SignalState.UNKNOWN, evidence=None),
            customer_demand=ExtractedSignal(value=SignalState.ACCELERATING, evidence="Mock customer demand evidence"),
            growth_drivers=["AI chips", "Data centers"],
            risks=["Supply chain", "Macro"],
            confidence=0.85
        )
