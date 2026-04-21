"""Price data service for stock market data."""

import yfinance as yf
from fastapi import HTTPException
import pandas as pd


def get_price_service(symbol: str, timeframe: str = "5m") -> list:
    """
    Fetch historical price data for a stock.

    Args:
        symbol: Stock symbol (e.g., "RELIANCE.NS")
        timeframe: Data interval ('5m', '15m', '1h', '1d', etc.)

    Returns:
        List of dicts with CLEAN OHLC data (latest 300 records).
    """

    try:
        stock = yf.Ticker(symbol)

        # 🔧 Robust period selection
        if timeframe == "5m":
            period = "7d"
        elif timeframe == "15m":
            period = "30d"
        elif timeframe == "1h":
            period = "60d"
        else:  # 1d and above
            period = "6mo"

        data = stock.history(period=period, interval=timeframe)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch price data: {str(e)}"
        )

    # 🔴 Handle empty response
    if data.empty:
        print(f"[ERROR] No data returned for {symbol} ({timeframe})")
        return []

    data = data.reset_index()

    # 🔍 Detect correct time column
    time_col = "Datetime" if "Datetime" in data.columns else "Date"

    # Keep only required columns
    data = data[[time_col, "Open", "High", "Low", "Close"]]

    # 🔧 Convert OHLC to numeric (important)
    for col in ["Open", "High", "Low", "Close"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    # 🔍 Identify valid candles (no NaN OHLC)
    valid_mask = data[["Open", "High", "Low", "Close"]].notna().all(axis=1)

    # Keep ONLY valid candles (including live if valid)
    data = data[valid_mask]


    # 🔧 Ensure correct chronological order
    data = data.sort_values(by=time_col)

    # Convert time to string (frontend safe)
    data[time_col] = data[time_col].astype(str)


    # Return last 300 valid candles
    return data.tail(300).to_dict(orient="records")