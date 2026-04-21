# mapping of human-readable timeframes to the values yfinance expects
# when fetching data.  Clients (including signal generator) should call
# :func:`resolve_timeframe` and then pass the returned ``interval`` and
# ``period`` arguments to the indicator helper.  The period is chosen so
# that there's enough historical data to compute the various indicators
# while keeping requests reasonably small.
#
# requested mapping per product requirements:
#   5m  -> 10d   (two weeks of 5‑minute bars)
#   15m -> 10d
#   1h  -> 30d
#   1d  -> 6mo
VALID_TIMEFRAMES = {
    "5m":  {"interval": "5m",  "period": "10d"},
    "15m": {"interval": "15m", "period": "10d"},
    "1h":  {"interval": "60m", "period": "30d"},
    "1d":  {"interval": "1d",  "period": "6mo"},
}

def resolve_timeframe(tf: str):
    if tf not in VALID_TIMEFRAMES:
        raise ValueError(f"Invalid timeframe: {tf}")
    return VALID_TIMEFRAMES[tf]