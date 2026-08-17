import re
from dataclasses import dataclass
from datetime import datetime
from app.domain.entities import NewsItem, NewsSentiment


@dataclass
class NewsEvent:
    title: str
    published_at: datetime
    sentiment: NewsSentiment
    items: list[NewsItem]
    
    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "publishedAt": self.published_at.isoformat(),
            "sentiment": self.sentiment.value,
            "sourceCount": len(self.items),
            "sources": [item.to_dict() for item in self.items]
        }


def _get_words(text: str) -> set[str]:
    words = re.findall(r'[a-z0-9]+', text.lower())
    stop_words = {"a", "an", "the", "and", "or", "but", "if", "because", "as", "what",
                  "when", "where", "how", "who", "whom", "this", "that", "these", "those",
                  "then", "just", "so", "than", "such", "both", "through", "about",
                  "for", "is", "of", "while", "during", "to", "with", "in", "on", "at", "by", "from",
                  "company", "news", "stock", "shares", "inc", "corp", "ltd"}
    return set(w for w in words if w not in stop_words and len(w) > 2)


def cluster_news(items: list[NewsItem]) -> list[NewsEvent]:
    if not items:
        return []
    
    # Sort items by date descending so the newest/most recent is the event leader
    items = sorted(items, key=lambda x: x.published_at, reverse=True)
    
    events: list[NewsEvent] = []
    
    for item in items:
        item_words = _get_words(item.title)
        if not item_words:
            # If title is empty or just stopwords, put it in its own event
            events.append(NewsEvent(title=item.title, published_at=item.published_at, sentiment=item.sentiment, items=[item]))
            continue
            
        found_cluster = False
        for event in events:
            # Time window: only cluster if within 4 days
            days_diff = abs((item.published_at - event.published_at).total_seconds()) / 86400.0
            if days_diff > 4.0:
                continue
                
            event_words = _get_words(event.title)
            if not event_words:
                continue
                
            # Jaccard similarity
            intersection = item_words.intersection(event_words)
            union = item_words.union(event_words)
            sim = len(intersection) / len(union) if union else 0
            
            # If similarity > 0.35, we consider it the same event
            if sim > 0.35:
                event.items.append(item)
                found_cluster = True
                break
                
        if not found_cluster:
            events.append(NewsEvent(title=item.title, published_at=item.published_at, sentiment=item.sentiment, items=[item]))
            
    return events
