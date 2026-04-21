"""Router for stock price endpoints."""

from fastapi import APIRouter

from services.price_service import get_price_service

router = APIRouter()


@router.get("/price")
def get_price(symbol: str, timeframe: str = "5m"):
    """Endpoint to fetch historical price data."""
    return get_price_service(symbol=symbol, timeframe=timeframe)
