from datetime import datetime, timezone
import yfinance as yf

from services.sentiment_service import analyze_financial_sentiment


def _safe_unix_from_iso(pub_date: str | None) -> int | None:
    """Convert an ISO timestamp into unix seconds."""
    if not pub_date:
        return None

    try:
        return int(datetime.fromisoformat(pub_date.replace("Z", "+00:00")).timestamp())
    except Exception:
        return None


def _extract_article_fields(item: dict) -> tuple[str | None, str | None, str | None, int | None]:
    """Handle both legacy and newer yfinance news payload formats."""
    content = item.get("content") if isinstance(item.get("content"), dict) else {}

    headline = item.get("title") or content.get("title")

    provider = content.get("provider") if isinstance(content.get("provider"), dict) else {}
    source = item.get("publisher") or provider.get("displayName")

    canonical_url = content.get("canonicalUrl") if isinstance(content.get("canonicalUrl"), dict) else {}
    click_url = content.get("clickThroughUrl") if isinstance(content.get("clickThroughUrl"), dict) else {}
    url_link = item.get("link") or canonical_url.get("url") or click_url.get("url")

    pt = item.get("providerPublishTime")
    if not pt:
        pt = _safe_unix_from_iso(content.get("pubDate") or content.get("displayTime"))

    return headline, source, url_link, pt


def get_news_service(symbol: str) -> list:
    """Fetch latest company news using yfinance and attach sentiment."""

    try:
        ticker = yf.Ticker(symbol)
        articles = ticker.news or []

        if not articles:
            print(f"No articles returned from yfinance for {symbol}.")
            return []

        cleaned = []

        for item in articles:
            headline, source, url_link, publish_unix = _extract_article_fields(item)

            if not headline:
                continue

            headline = headline or ""

            try:
                sentiment = analyze_financial_sentiment(headline)
            except Exception as e:
                print(f"Sentiment analysis failed for headline '{headline}': {e}")
                sentiment = {"compound": 0.0, "label": "neutral"}

            print("HEADLINE:", headline)
            print("FINAL SCORE:", sentiment["compound"])
            print("LABEL:", sentiment["label"])

            published_time = None
            if publish_unix:
                try:
                    published_time = datetime.fromtimestamp(
                        publish_unix,
                        tz=timezone.utc,
                    ).strftime("%Y-%m-%d %H:%M:%S")
                except Exception:
                    published_time = None

            cleaned.append(
                {
                    "headline": headline,
                    "source": source,
                    "url": url_link,
                    "published_time": published_time,
                    "sentiment_score": sentiment["compound"],
                    "sentiment_label": sentiment["label"],
                    "publish_unix": publish_unix or 0,
                }
            )

        cleaned.sort(key=lambda article: article["publish_unix"], reverse=True)

        for article in cleaned:
            article.pop("publish_unix", None)

        return cleaned[:10]

    except Exception as e:
        print(f"News service error for {symbol}: {e}")
        return []