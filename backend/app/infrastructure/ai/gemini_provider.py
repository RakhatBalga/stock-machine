from google import genai
from google.genai import types

from app.intelligence.domain.management import ManagementAnalysis, ManagementAnalysisProvider


class GeminiProvider(ManagementAnalysisProvider):
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    async def analyze(self, current_text: str, previous_text: str | None = None) -> ManagementAnalysis:
        prompt = (
            "You are a financial analyst extracting structured signals from management commentary.\n"
            "Analyze the following text excerpts from a company's SEC filings or earnings calls.\n"
            "If `Previous Period Text` is provided, compare `Current Period Text` to it to determine the CHANGE in sentiment or outlook. "
            "For example, if previously demand was 'weak' and now it is 'stabilizing', the change is 'improving'.\n"
            "If no previous text is provided, extract the absolute sentiment.\n\n"
            "For each signal category, provide a value from the allowed ENUM and an exact short quote (evidence) supporting it. "
            "If there is no evidence for a category, use 'unknown' and null evidence. DO NOT hallucinate evidence.\n\n"
        )
        
        if previous_text:
            prompt += f"--- Previous Period Text ---\n{previous_text}\n\n"
        
        prompt += f"--- Current Period Text ---\n{current_text}\n"

        response = await self.client.aio.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ManagementAnalysis,
                temperature=0.0,
            ),
        )
        
        if not response.parsed:
            raise ValueError("Gemini failed to return parsed JSON")
            
        return response.parsed

    async def discover_trend_beneficiaries(self, trend_name: str, supply_chain_nodes: list[str]) -> list[str]:
        prompt = (
            f"You are a financial analyst specializing in market mapping.\n"
            f"Given the macroeconomic or technological trend '{trend_name}', and the following supply chain nodes:\n"
            f"{', '.join(supply_chain_nodes)}\n\n"
            f"Identify 5 to 10 highly relevant publicly traded US stock tickers that are key beneficiaries across these nodes.\n"
            f"Return ONLY a list of strings (e.g., [\"AAPL\", \"MSFT\", \"NVDA\"]). Do not include exchange prefixes."
        )

        from pydantic import BaseModel
        class TickerList(BaseModel):
            tickers: list[str]

        response = await self.client.aio.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=TickerList,
                temperature=0.1,
            ),
        )
        
        if not response.parsed:
            return []
            
        return response.parsed.tickers
