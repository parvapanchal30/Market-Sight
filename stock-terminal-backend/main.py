import sys
import os
 # Load environment variables from .env file
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# Add current directory to Python path for imports to work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from routers.indicators import router as indicators_router
from routers.price import router as price_router
from routers.news import router as news_router
from routers.signal import router as signal_router
from routers.nifty50 import router as nifty_router
from routers.market_insight import router as market_insight_router

FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Include routers
app.include_router(indicators_router)
app.include_router(price_router)
app.include_router(news_router)
app.include_router(signal_router)
app.include_router(nifty_router)
app.include_router(market_insight_router)

@app.get("/")
def root():
    return {"message": "Stock Terminal Backend Running"}
