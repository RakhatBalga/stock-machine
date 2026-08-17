from app.domain.entities import NewsSentiment
from app.domain.news_sentiment import classify_news_sentiment


def test_positive_financial_headline() -> None:
    result = classify_news_sentiment("Shares rally after strong earnings beat")
    assert result is NewsSentiment.POSITIVE


def test_negative_financial_headline() -> None:
    result = classify_news_sentiment("Stock drops after profit warning and downgrade")
    assert result is NewsSentiment.NEGATIVE


def test_ambiguous_headline_is_neutral() -> None:
    result = classify_news_sentiment("Company schedules annual shareholder meeting")
    assert result is NewsSentiment.NEUTRAL
