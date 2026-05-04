# Market Sight

Market Sight is a full-stack stock market dashboard for NIFTY-focused tracking. It combines a FastAPI backend with a React + Vite frontend to show live price data, technical indicators, trading signals, recent news sentiment, and AI-generated market insight.

## Features

- NIFTY 50 dashboard with quick stock cards
- Technical indicators including RSI, MACD, SMA, EMA, and Bollinger Bands
- Bullish, bearish, and neutral signal generation
- News feed with sentiment highlighted (green for positive, red for negative, grey for neutral)
- AI-generated market insight for a selected stock

## Tech Stack

- Frontend: React, Vite, Axios, React Router
- Backend: FastAPI, yfinance, pandas, ta, nltk, OpenAI-compatible client

## Project Structure

```text
MarketSight/
|- stock-terminal-backend/
|- stock-terminal-frontend/
|- README.md
```

## Environment Variables

Create these local files before running the app:

- `stock-terminal-backend/.env`
- `stock-terminal-frontend/.env`

Backend:

```env
OPENAI_API_KEY=your_api_key_here
```

Frontend:

```env
VITE_LOGO_DEV_TOKEN=your_logo_dev_token_here
```

Example template files are already included:

- `stock-terminal-backend/.env.example`
- `stock-terminal-frontend/.env.example`

## Run Locally

### 1. Start the backend

```powershell
cd stock-terminal-backend
pip install fastapi uvicorn python-dotenv openai yfinance pandas ta nltk
python -c "import nltk; nltk.download('vader_lexicon')"
uvicorn main:app --reload --port 8000
```

Backend runs at `http://localhost:8000`.

### 2. Start the frontend

Open a second terminal:

```powershell
cd stock-terminal-frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

## Main API Routes

- `GET /nifty50`
- `GET /price`
- `GET /indicators`
- `GET /signal`
- `GET /news`
- `GET /market-insight`

## Notes

- The backend allows CORS from `http://localhost:5173`.
- Secret `.env` files are excluded from Git through the root `.gitignore`.
- The AI insight service reads `OPENAI_API_KEY` from the backend `.env`.

