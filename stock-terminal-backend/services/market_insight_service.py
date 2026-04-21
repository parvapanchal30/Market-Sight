import os
import traceback
import sys
from dotenv import load_dotenv

from services.price_service import get_price_service
from services.indicator_service import get_indicators_service
from services.news_service import get_news_service

from openai import OpenAI

# ---- Setup ----
load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")

client = OpenAI(
    api_key=openai_api_key,
    base_url="https://api.groq.com/openai/v1"
)

# ---- AI Insight ----
def generate_market_insight(data):
    prompt = f"""
    You are a stock market analyst.

    Given the following data:
    {data}

    Generate a concise 3-4 line market insight including:
    - Trend direction
    - Strength (momentum)
    - Sentiment impact
    - Possible outlook

    Keep it short and professional.
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a financial analyst."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


# ---- MAIN SERVICE ----
def get_market_insight(symbol="INFY.NS", timeframe="5m"):
    try:
        # ✅ FIX 1: correct argument order
        price_data = get_price_service(symbol, timeframe)

        # ✅ FIX 2: indicator uses price_data (NEW ARCH)
        indicators_data = get_indicators_service(price_data)

        news = get_news_service(symbol)

        # print(f"[DEBUG] price_data len: {len(price_data)}")
        # print(f"[DEBUG] indicators_data len: {len(indicators_data)}")
        # print(f"[DEBUG] news len: {len(news)}")

        # ---- PRICE LOGIC ----
        if not price_data or len(price_data) < 2:
            latest_price = None
            prev_price = None
            price_change_pct = 0
        else:
            latest_price = price_data[-1].get("Close")
            prev_price = price_data[-2].get("Close")

            if latest_price is not None and prev_price not in (None, 0):
                price_change_pct = ((latest_price - prev_price) / prev_price) * 100
            else:
                price_change_pct = 0

        # ---- INDICATOR EXTRACTION ----
        latest = indicators_data[-1] if indicators_data else {}

        print(f"[DEBUG] latest indicator row: {latest}")

        rsi = latest.get("rsi_14")
        macd = latest.get("macd")
        macd_signal = latest.get("macd_signal")
        sma = latest.get("sma_20")
        price = latest.get("Close")
        bb_upper = latest.get("bb_upper")
        bb_lower = latest.get("bb_lower")

        # ---- TRANSFORM ----
        if rsi is None:
            rsi_label = "unknown"
        elif rsi > 70:
            rsi_label = "overbought"
        elif rsi < 30:
            rsi_label = "oversold"
        else:
            rsi_label = "neutral"

        if macd is not None and macd_signal is not None:
            macd_trend = "bullish" if macd > macd_signal else "bearish"
        else:
            macd_trend = "unknown"

        if price is not None and sma is not None:
            trend = "uptrend" if price > sma else "downtrend"
        else:
            trend = "unknown"

        if price is not None and bb_upper is not None and price > bb_upper:
            bb_position = "above upper band"
        elif price is not None and bb_lower is not None and price < bb_lower:
            bb_position = "below lower band"
        elif price is not None and bb_upper is not None and bb_lower is not None:
            bb_position = "within bands"
        else:
            bb_position = "unknown"

        # ---- SENTIMENT ----
        scores = [
            n.get("sentiment_score")
            for n in news
            if n.get("sentiment_score") is not None
        ]

        avg_sentiment = sum(scores) / len(scores) if scores else 0

        sentiment_label = (
            "positive" if avg_sentiment > 0.2 else
            "negative" if avg_sentiment < -0.2 else
            "neutral"
        )

        # ---- FINAL PAYLOAD ----
        data = {
            "price": round(latest_price, 2) if latest_price is not None else "unknown",
            "price_change_pct": round(price_change_pct, 2),
            "trend": trend,
            "rsi": rsi_label,
            "macd": macd_trend,
            "bollinger": bb_position,
            "sentiment_score": round(avg_sentiment, 2),
            "sentiment": sentiment_label
        }

        # ---- AI GENERATION ----
        try:
            return generate_market_insight(data)
        except Exception:
            traceback.print_exc(file=sys.stderr)
            return "AI insight unavailable (API/quota issue)"

    except Exception:
        traceback.print_exc(file=sys.stderr)
        return "Market insight failed (backend error)"