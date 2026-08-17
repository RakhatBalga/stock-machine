from app.domain.entities import NewsSentiment

POSITIVE_TERMS = {
    "beat", "beats", "growth", "gain", "gains", "higher", "rally", "rallied",
    "rise", "rises", "surge", "surges", "upside", "upgrade", "record", "strong",
    "profit", "profits", "outperform", "bullish", "boost", "wins", "expands",
}
NEGATIVE_TERMS = {
    "cut", "cuts", "decline", "declines", "down", "downgrade", "fall", "falls",
    "loss", "losses", "lower", "miss", "misses", "risk", "risks", "selloff",
    "slump", "weak", "warning", "probe", "lawsuit", "layoffs", "drops", "trimmed",
}


def classify_news_sentiment(title: str) -> NewsSentiment:
    words = {word.strip(".,:;!?()[]{}'\"—-").lower() for word in title.split()}
    positive_score = len(words & POSITIVE_TERMS)
    negative_score = len(words & NEGATIVE_TERMS)
    if positive_score > negative_score:
        return NewsSentiment.POSITIVE
    if negative_score > positive_score:
        return NewsSentiment.NEGATIVE
    return NewsSentiment.NEUTRAL
