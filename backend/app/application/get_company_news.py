from app.application.ports import CompanyNewsGateway
from app.domain.news_sentiment import classify_news_sentiment
from app.domain.news_clustering import cluster_news
from dataclasses import replace

class GetCompanyNews:
    def __init__(self, gateway: CompanyNewsGateway) -> None:
        self.gateway = gateway

    async def execute(self, ticker: str) -> list[dict]:
        raw_items = await self.gateway.load_news(ticker.strip().upper())
        
        # Classify sentiment for each item
        classified_items = []
        for item in raw_items:
            sentiment = classify_news_sentiment(item.title)
            classified_items.append(replace(item, sentiment=sentiment))
            
        # Cluster items into events
        events = cluster_news(classified_items)
        
        # Return dict representations
        return [event.to_dict() for event in events]
