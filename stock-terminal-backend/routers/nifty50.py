import time
from fastapi import APIRouter
import yfinance as yf
import math

nifty50_symbols = [
    "ADANIENT.NS", "ADANIPORTS.NS", "APOLLOHOSP.NS", "ASIANPAINT.NS",
    "AXISBANK.NS", "BAJAJ-AUTO.NS", "BAJFINANCE.NS", "BAJAJFINSV.NS",
    "BEL.NS", "BHARTIARTL.NS", "BPCL.NS", "BRITANNIA.NS",
    "CIPLA.NS", "COALINDIA.NS", "DRREDDY.NS", "EICHERMOT.NS",
    "GRASIM.NS", "HCLTECH.NS", "HDFCBANK.NS", "HDFCLIFE.NS",
    "HEROMOTOCO.NS", "HINDALCO.NS", "HINDUNILVR.NS", "ICICIBANK.NS",
    "ITC.NS", "INDUSINDBK.NS", "INFY.NS", "JSWSTEEL.NS",
    "KOTAKBANK.NS", "LT.NS", "M&M.NS", "MARUTI.NS",
    "NESTLEIND.NS", "NTPC.NS", "ONGC.NS", "POWERGRID.NS",
    "RELIANCE.NS", "SBILIFE.NS", "SBIN.NS", "SUNPHARMA.NS",
    "TCS.NS", "TATACONSUM.NS", "TATAMOTORS.NS", "TATASTEEL.NS",
    "TECHM.NS", "TITAN.NS", "ULTRACEMCO.NS", "WIPRO.NS"
]

router = APIRouter()

_cache = {"data": None, "timestamp": 0}
CACHE_TTL = 30  # seconds

@router.get("/nifty50")
def get_nifty50():
    now = time.time()
    if _cache["data"] is not None and now - _cache["timestamp"] < CACHE_TTL:
        return _cache["data"]

    try:
        data = yf.download(
            tickers=" ".join(nifty50_symbols),
            period="1d",
            interval="5m",
            group_by="ticker",
            threads=True
        )
    except Exception as e:
        print(f"Download error: {e}")
        return []

    if data is None or data.empty:
        return []

    result = []
    for symbol in nifty50_symbols:
        try:
            # skip if symbol not returned
            if symbol not in data:
                continue

            stock_data = data[symbol]

            # skip empty dataframe
            if stock_data is None or stock_data.empty:
                continue

            # ensure required columns exist
            if 'Open' not in stock_data or 'Close' not in stock_data:
                continue

            
            open_price = stock_data['Open'].iloc[0]
            current_price = stock_data['Close'].iloc[-1]

            # 🚨 ADD THIS BLOCK RIGHT HERE
            if (
                open_price is None or
                current_price is None or
                math.isnan(open_price) or
                math.isnan(current_price) or
                open_price == 0
            ):
                continue

            percent_change = ((current_price - open_price) / open_price) * 100

            # ALSO validate result
            if math.isnan(percent_change):
                continue

            result.append({
                "symbol": symbol.replace(".NS", ""),
                "price": round(float(current_price), 2),
                "change": round(float(percent_change), 2)
            })

        except Exception as e:
            print(f"Error processing {symbol}: {e}")
            continue

    result.sort(key=lambda x: x["change"], reverse=True)
    _cache["data"] = result
    _cache["timestamp"] = now
    return result
