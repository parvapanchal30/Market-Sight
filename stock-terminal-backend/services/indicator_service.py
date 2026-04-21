"""Indicator calculation service for stock data analysis."""

import pandas as pd
from fastapi import HTTPException
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands
import math

def get_indicators_service(price_data: list) -> list:
    """
    Compute technical indicators from cleaned price data.

    Args:
        price_data: List of dicts containing OHLC data

    Returns:
        List of dicts with OHLC + indicators
    """

    if not price_data:
        return []

    try:
        df = pd.DataFrame(price_data)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to convert price data to DataFrame: {str(e)}"
        )

    # 🔍 Detect time column
    time_col = "Datetime" if "Datetime" in df.columns else "Date" if "Date" in df.columns else None

    if not time_col:
        raise HTTPException(
            status_code=400,
            detail="No valid time column found in price data"
        )

    # 🔧 Ensure numeric OHLC (critical)
    for col in ["Open", "High", "Low", "Close"]:
        if col not in df.columns:
            raise HTTPException(
                status_code=400,
                detail=f"Missing column: {col}"
            )
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 🔥 Remove invalid rows (fixes chart crash + bad indicators)
    df = df.dropna(subset=["Open", "High", "Low", "Close"])

    if df.empty:
        return []

    close = df["Close"]

    # --- Indicators ---

    # SMA / EMA / Bollinger (need 20 points)
    if len(df) >= 20:
        df["sma_20"] = SMAIndicator(close, window=20).sma_indicator()
        df["ema_20"] = EMAIndicator(close, window=20).ema_indicator()

        bb = BollingerBands(close, window=20)
        df["bb_upper"] = bb.bollinger_hband()
        df["bb_middle"] = bb.bollinger_mavg()
        df["bb_lower"] = bb.bollinger_lband()
    else:
        df["sma_20"] = None
        df["ema_20"] = None
        df["bb_upper"] = None
        df["bb_middle"] = None
        df["bb_lower"] = None

    # RSI (needs 14)
    if len(df) >= 14:
        df["rsi_14"] = RSIIndicator(close, window=14).rsi()
    else:
        df["rsi_14"] = None

    # MACD (needs ~26)
    if len(df) >= 26:
        macd = MACD(close)
        df["macd"] = macd.macd()
        df["macd_signal"] = macd.macd_signal()
        df["macd_hist"] = macd.macd_diff()
    else:
        df["macd"] = None
        df["macd_signal"] = None
        df["macd_hist"] = None

    # 🧹 Convert NaN → None for JSON safety
    df = df.where(pd.notna(df), None)

    # ✅ Keep only required columns (optional but clean)
    final_columns = [
        time_col, "Open", "High", "Low", "Close",
        "sma_20", "ema_20",
        "bb_upper", "bb_middle", "bb_lower",
        "rsi_14",
        "macd", "macd_signal", "macd_hist"
    ]

    df = df[final_columns]

    # 🔍 Debug (keep during development)
    print("\n[DEBUG] Indicator last row:")
    print(df.tail(1).to_dict(orient="records")[0])

    import math

    records = df.to_dict(orient="records")

    cleaned_records = []
    for record in records:
        cleaned_record = {}
        for key, value in record.items():
            if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
                cleaned_record[key] = None
            else:
                cleaned_record[key] = value
        cleaned_records.append(cleaned_record)

    return cleaned_records