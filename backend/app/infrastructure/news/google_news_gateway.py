from datetime import UTC
from email.utils import parsedate_to_datetime
from urllib.parse import urlencode
from xml.etree import ElementTree

import httpx

from app.domain.entities import NewsItem


class GoogleNewsGateway:
    async def load_news(self, ticker: str) -> list[NewsItem]:
        if not ticker or len(ticker) > 12:
            raise ValueError("Invalid ticker")
        query = urlencode({"q": f"{ticker} stock", "hl": "en-US", "gl": "US", "ceid": "US:en"})
        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            response = await client.get(f"https://news.google.com/rss/search?{query}")
            response.raise_for_status()
        root = ElementTree.fromstring(response.text)
        result = []
        for item in root.findall(".//item")[:20]:
            source = item.find("source")
            published = parsedate_to_datetime(item.findtext("pubDate", ""))
            result.append(NewsItem(
                title=item.findtext("title", "Company news"),
                source=(source.text or "News") if source is not None else "News",
                published_at=published.astimezone(UTC),
                url=item.findtext("link", "https://news.google.com"),
            ))
        return result
