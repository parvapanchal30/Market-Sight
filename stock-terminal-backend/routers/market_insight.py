
from fastapi import APIRouter, Query, HTTPException
from services.market_insight_service import get_market_insight
import traceback

router = APIRouter(
    prefix="/market-insight",
    tags=["Market Insight"]
)


@router.get("")
@router.get("/")
def market_insight(
    symbol: str = Query("INFY.NS", description="Stock symbol"),
    timeframe: str = Query("5m", description="Timeframe (5m, 15m, 1h, 1d)")
):
    """
    Generate AI-based market insight using:
    - Price data
    - Technical indicators
    - News sentiment
    """
    try:
        insight = get_market_insight(symbol, timeframe)
        return {
            "symbol": symbol,
            "timeframe": timeframe,
            "insight": insight
        }
    except Exception as e:
        import sys
        traceback.print_exc(file=sys.stderr)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate market insight: {str(e)}"
        )