from fastapi import APIRouter

from services.news_service import get_news_service

router = APIRouter()

@router.get("/news")
def get_news(symbol: str = "INFY.NS"):
    """Endpoint to fetch news articles with sentiment analysis."""
    return get_news_service(symbol=symbol)