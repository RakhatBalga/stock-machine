import pytest
from app.intelligence.domain.management import (
    calculate_management_change_score,
    ManagementAnalysis,
    ExtractedSignal,
    SignalState
)
from app.infrastructure.sec.mda_extractor import extract_mda_and_commentary
from app.infrastructure.ai.mock_provider import MockProvider

def test_extract_mda_and_commentary():
    html_text = """
    <html>
    <body>
    Some random text.
    Item 7. Management's Discussion and Analysis
    This is the MD&A section. We see strong demand.
    Item 8. Financial Statements
    </body>
    </html>
    """
    extracted = extract_mda_and_commentary(html_text)
    assert "This is the MD&A section" in extracted
    assert "Some random text" not in extracted

def test_calculate_management_change_score_improving():
    analysis = ManagementAnalysis(
        guidance=ExtractedSignal(value=SignalState.ACCELERATING, evidence="Guidance raised"),
        demand=ExtractedSignal(value=SignalState.IMPROVING, evidence="Demand is strong"),
        margin_outlook=ExtractedSignal(value=SignalState.STABLE, evidence="Margins stable"),
        backlog=ExtractedSignal(value=SignalState.STABLE, evidence="Backlog stable"),
        pricing=ExtractedSignal(value=SignalState.STABLE, evidence="Pricing stable"),
        capacity=ExtractedSignal(value=SignalState.STABLE, evidence="Capacity stable"),
        capex=ExtractedSignal(value=SignalState.STABLE, evidence="Capex stable"),
        customer_demand=ExtractedSignal(value=SignalState.IMPROVING, evidence="Customer demand improving"),
        confidence=0.80,
        risks=[],
        growth_drivers=["New product"]
    )
    # guidance (+15), demand (+10), customer_demand (+5)
    # drivers: 1 -> +2
    # 50 + 15 + 10 + 5 + 2 = 82
    score = calculate_management_change_score(analysis)
    assert score == 82.0

def test_calculate_management_change_score_weakening():
    analysis = ManagementAnalysis(
        guidance=ExtractedSignal(value=SignalState.DECREASING, evidence="Guidance lowered"),
        demand=ExtractedSignal(value=SignalState.WEAKENING, evidence="Demand is weak"),
        margin_outlook=ExtractedSignal(value=SignalState.DECREASING, evidence="Margins decreasing"),
        backlog=ExtractedSignal(value=SignalState.STABLE, evidence="Backlog stable"),
        pricing=ExtractedSignal(value=SignalState.STABLE, evidence="Pricing stable"),
        capacity=ExtractedSignal(value=SignalState.STABLE, evidence="Capacity stable"),
        capex=ExtractedSignal(value=SignalState.STABLE, evidence="Capex stable"),
        customer_demand=ExtractedSignal(value=SignalState.WEAKENING, evidence="Customer demand weakening"),
        confidence=0.90,
        risks=["Supply chain issues", "Inflation"],
        growth_drivers=[]
    )
    # guidance (-15), demand (-10), margin (-10), customer_demand (-5)
    # risks: 2 -> -4
    # 50 - 15 - 10 - 10 - 5 - 4 = 6
    score = calculate_management_change_score(analysis)
    assert score == 6.0

@pytest.mark.asyncio
async def test_mock_provider():
    provider = MockProvider()
    analysis = await provider.analyze("Some MD&A text about AI demand growing fast.", None)
    
    assert analysis.demand.value == SignalState.ACCELERATING
    assert "mock demand evidence" in analysis.demand.evidence.lower()
    
    score = calculate_management_change_score(analysis)
    # Accelerating demand -> 50 + 10 = 60 (at least)
    assert score > 50.0
