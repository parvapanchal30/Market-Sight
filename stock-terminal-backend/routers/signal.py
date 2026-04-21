# app/routers/signal.py

from fastapi import APIRouter, Query
from services.signal_service import generate_signal

router = APIRouter()

@router.get("/signal")
def get_signal(
    symbol: str = Query("INFY.NS",
                        examples={"example": {"summary": "sample ticker", "value": "INFY.NS"}}),
    timeframe: str = Query("1d",
                          examples={"example": {"summary": "interval", "value": "1d"}})
):
    """
    Get trading signal for a symbol and timeframe.

    The returned dictionary (produced by the signal service) contains:
    ``signal`` (Bullish/Bearish/Neutral), ``confidence`` and an ``explanation`` list
    of human‑readable reasoning steps.  Frontend clients import the explanation and
    render it along with the badge color.
    """
    result = generate_signal(symbol=symbol, timeframe=timeframe)
    return result