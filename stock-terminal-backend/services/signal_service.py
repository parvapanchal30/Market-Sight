# app/services/signal_service.py

import pandas as pd
from fastapi import HTTPException

from routers.indicators import get_indicators

def generate_signal(symbol: str, timeframe: str):
    """
    Generate trading signal based on latest indicator values.

    The router passes ``timeframe`` but the indicator helper expects
    ``interval``.  We convert the returned list of records into a
    DataFrame for ease of processing.
    """
    try:
        # figure out the correct interval/period for this timeframe
        from services.timeframe_service import resolve_timeframe

        resolved = resolve_timeframe(timeframe)
        interval = resolved["interval"]
        period = resolved["period"]

        # 1️⃣ Fetch raw records from the indicator router helper
        # note: the router helper expects the raw interval value as `timeframe`
        records = get_indicators(symbol=symbol, timeframe=interval, period=period)
        df = pd.DataFrame(records)

        if df.empty:
            raise ValueError(f"Indicator data not available for symbol={symbol} timeframe={timeframe}")

        # 2️⃣ Extract latest row only
        latest = df.iloc[-1]

        score = 0
        explanation = []

        close = latest["Close"]
        sma20 = latest["sma_20"]
        rsi = latest["rsi_14"]
        macd = latest["macd"]
        macd_signal = latest["macd_signal"]
        bb_upper = latest["bb_upper"]
        bb_lower = latest["bb_lower"]

        # --- Rule 1: Close vs SMA20 ---
        if close > sma20:
            score += 1
            explanation.append("Price above SMA20 (short-term uptrend)")
        else:
            score -= 1
            explanation.append("Price below SMA20 (short-term downtrend)")

        # --- Rule 2: RSI ---
        if rsi > 55:
            score += 1
            explanation.append("RSI above 55 (bullish momentum)")
        elif rsi < 45:
            score -= 1
            explanation.append("RSI below 45 (bearish momentum)")
        else:
            explanation.append("RSI neutral")

        # --- Rule 3: MACD ---
        if macd > macd_signal:
            score += 1
            explanation.append("MACD above Signal line")
        else:
            score -= 1
            explanation.append("MACD below Signal line")

        # --- Rule 4: Bollinger Band Position ---
        if close <= bb_lower:
            score += 1
            explanation.append("Price near lower Bollinger Band (potential reversal up)")
        elif close >= bb_upper:
            score -= 1
            explanation.append("Price near upper Bollinger Band (potential reversal down)")
        else:
            explanation.append("Price within Bollinger Bands")

        # --- Final Decision ---
        if score >= 2:
            signal = "Bullish"
        elif score <= -2:
            signal = "Bearish"
        else:
            signal = "Neutral"

        confidence = abs(score) / 4

        return {
            "signal": signal,
            "confidence": round(confidence, 2),
            "explanation": explanation
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"signal computation failed: {exc}")
