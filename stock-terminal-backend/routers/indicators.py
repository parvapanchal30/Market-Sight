"""Router for stock indicator endpoints."""

from fastapi import APIRouter

from services.indicator_service import get_indicators_service
from services.timeframe_service import resolve_timeframe
from services.price_service import get_price_service
router = APIRouter()


@router.get("/indicators")
def get_indicators(symbol: str = "INFY.NS", timeframe: str = "1d", period: str | None = None):
    """Endpoint to fetch stock indicators.

    If the caller omits ``period`` we derive it from the provided
    timeframe using :func:`resolve_timeframe`.  This keeps the
    interface simple for clients such as the signal generator.
    """
    if period is None:
        resolved = resolve_timeframe(timeframe)
        # the resolver returns a dict with both interval & period
        period = resolved["period"]
        timeframe = resolved["interval"]

    return get_indicators_service(price_data=get_price_service(symbol=symbol, timeframe=timeframe))
