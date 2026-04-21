import yfinance as yf
import pandas as pd

from price_service import get_price_service
from indicator_service import get_indicators_service


def test_raw_yahoo(symbol="ASIANPAINT.NS"):
    print("\n========== RAW YAHOO TEST ==========")

    data = yf.download(symbol, period="6mo", interval="1d")

    if data.empty:
        print("[ERROR] Yahoo returned EMPTY data")
        return None

    data = data.reset_index()

    print("\n[RAW LAST 5 ROWS]")
    print(data.tail(5))

    return data


def test_price_service(symbol="ASIANPAINT.NS", timeframe="1d"):
    print("\n========== PRICE SERVICE TEST ==========")

    print(f"[INPUT] symbol={symbol}, timeframe={timeframe}")

    price_data = get_price_service(symbol, timeframe)

    print(f"[RESULT] price_data length: {len(price_data)}")

    if not price_data:
        print("[ERROR] price_service returned EMPTY data")
        return None

    print("\n[LAST 3 CLEANED ROWS]")
    for row in price_data[-3:]:
        print(row)

    return price_data


def test_indicator_service(price_data):
    print("\n========== INDICATOR SERVICE TEST ==========")

    if not price_data:
        print("[SKIP] No price data")
        return

    indicators = get_indicators_service(price_data)

    print(f"[RESULT] indicators length: {len(indicators)}")

    if indicators:
        print("\n[LATEST INDICATOR ROW]")
        print(indicators[-1])


def check_latest_dates(raw_df, price_data):
    print("\n========== DATE CONSISTENCY CHECK ==========")

    raw_last = str(raw_df.iloc[-1]["Date"]) if raw_df is not None else None
    cleaned_last = price_data[-1].get("Date") if price_data else None

    print(f"[RAW LAST DATE]     {raw_last}")
    print(f"[CLEANED LAST DATE] {cleaned_last}")

    if raw_last == cleaned_last:
        print("✅ OK: Latest candle is correctly preserved")
    else:
        print("⚠️ MISMATCH: Latest candle missing after cleaning")


def check_nan_in_raw(raw_df):
    print("\n========== RAW NaN CHECK ==========")

    last_row = raw_df.iloc[-1]

    print("\n[LAST RAW ROW]")
    print(last_row)

    if last_row[["Open", "High", "Low", "Close"]].isnull().any():
        print("⚠️ Latest candle is INCOMPLETE (NaN present)")
    else:
        print("✅ Latest candle is COMPLETE")


def run_all_tests():
    symbol = "ASIANPAINT.NS"
    timeframe = "1d"

    print("\n==============================")
    print(" RUNNING FULL DIAGNOSTIC TEST ")
    print("==============================")

    # 1. Raw Yahoo test
    raw_df = test_raw_yahoo(symbol)

    if raw_df is not None:
        check_nan_in_raw(raw_df)

    # 2. Price service test
    price_data = test_price_service(symbol, timeframe)

    # 3. Compare dates
    if raw_df is not None and price_data:
        check_latest_dates(raw_df, price_data)

    # 4. Indicator test
    test_indicator_service(price_data)


if __name__ == "__main__":
    run_all_tests()