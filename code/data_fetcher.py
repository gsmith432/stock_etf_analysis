"""
Data fetcher for the Asset Performance Matrix.

Uses yfinance for US stocks/ETFs and CoinGecko for cryptocurrencies.
Returns historical daily prices plus fundamentals for stocks.
"""

import os
import time
from datetime import datetime
from typing import Any, Dict, Optional

import pandas as pd
import requests
import yfinance as yf

# Tickers where the Yahoo Finance symbol differs from the display ticker.
# Note: ALL-PJ is Yahoo's preferred Series J symbol; do not map it to ALL
# (common stock).
YF_OVERRIDES = {
    "HCII": "HCI",
}

PERIODS = {
    "7_day": 7,
    "14_day": 14,
    "1_month": 30,
    "3_month": 90,
    "6_month": 180,
    "1_year": 365,
}

# CoinGecko's free public API limits historical market-chart data to 365 days,
# so the longest supported period is 1 year.
MAX_HISTORY_DAYS = 365


def _yf_symbol(ticker: str) -> str:
    """Map watchlist ticker to Yahoo Finance symbol."""
    return YF_OVERRIDES.get(ticker.upper(), ticker)


def _fmt_price(value: Optional[float]) -> str:
    if value is None or value != value:
        return "—"
    return f"${value:,.2f}"


def _fmt_large(value: Optional[float]) -> str:
    if value is None or value != value:
        return "—"
    if value >= 1e12:
        return f"${value / 1e12:.2f}T"
    if value >= 1e9:
        return f"${value / 1e9:.2f}B"
    if value >= 1e6:
        return f"${value / 1e6:.2f}M"
    return f"${value:,.0f}"


def get_stock_history(ticker: str) -> Optional[pd.DataFrame]:
    """Fetch ~2 years of daily price history for a stock or ETF."""
    yf_symbol = _yf_symbol(ticker)
    try:
        t = yf.Ticker(yf_symbol)
        df = t.history(period="1y", interval="1d")
        if df.empty:
            print(f"  No price history returned for {ticker}")
            return None
        df = df.reset_index()
        price_col = "Adj Close" if "Adj Close" in df.columns else "Close"
        df = df.rename(columns={price_col: "Close"})
        df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None)
        return df[["Date", "Close"]].sort_values("Date").reset_index(drop=True)
    except Exception as e:
        print(f"  Error fetching stock history for {ticker}: {e}")
        return None


def get_stock_fundamentals(ticker: str) -> Dict[str, str]:
    """Fetch current price, market cap, revenue, and net income for a stock."""
    yf_symbol = _yf_symbol(ticker)
    try:
        info = yf.Ticker(yf_symbol).info
        price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose")
        return {
            "price": _fmt_price(price),
            "market_cap": _fmt_large(info.get("marketCap")),
            "revenue": _fmt_large(info.get("totalRevenue")),
            "net_income": _fmt_large(info.get("netIncomeToCommon")),
        }
    except Exception as e:
        print(f"  Error fetching fundamentals for {ticker}: {e}")
        return {"price": "—", "market_cap": "—", "revenue": "—", "net_income": "—"}


def get_crypto_history(cg_id: str) -> Optional[pd.DataFrame]:
    """Fetch one year of daily price history for a CoinGecko crypto id."""
    # The public CoinGecko API has a low rate limit. 20 cryptos at ~5s spacing
    # takes ~100s total (~12 calls/min), which is safe for the free tier.
    time.sleep(5.0)

    url = f"https://api.coingecko.com/api/v3/coins/{cg_id}/market_chart"
    params = {"vs_currency": "usd", "days": MAX_HISTORY_DAYS, "interval": "daily"}
    headers = {}
    api_key = os.getenv("COINGECKO_API_KEY")
    if api_key:
        headers["x-cg-demo-api-key"] = api_key
    max_retries = 3

    for attempt in range(max_retries):
        try:
            r = requests.get(url, params=params, headers=headers, timeout=30)
            r.raise_for_status()
            data = r.json()
            prices = data.get("prices", [])
            if not prices:
                print(f"  No crypto history returned for {cg_id}")
                return None
            df = pd.DataFrame(prices, columns=["timestamp", "Close"])
            df["Date"] = pd.to_datetime(df["timestamp"], unit="ms").dt.tz_localize(None)
            return df[["Date", "Close"]].sort_values("Date").reset_index(drop=True)
        except requests.exceptions.HTTPError as e:
            if r.status_code == 429 and attempt < max_retries - 1:
                wait = 30 * (attempt + 1)
                print(f"  Rate limited for {cg_id}, retrying in {wait}s...")
                time.sleep(wait)
                continue
            print(f"  Error fetching crypto history for {cg_id}: {e}")
            return None
        except Exception as e:
            print(f"  Error fetching crypto history for {cg_id}: {e}")
            return None
    return None


def analyze_price_performance(ticker: str, category: str = "Stock") -> Optional[Dict[str, Any]]:
    """
    Analyze price performance over multiple periods for a single asset.

    Args:
        ticker: Stock/ETF ticker or CoinGecko crypto id.
        category: One of 'Stock', 'ETF', or 'Crypto'.

    Returns:
        Dict with current price, period changes, and (for stocks) fundamentals.
    """
    is_crypto = category == "Crypto"

    if is_crypto:
        df = get_crypto_history(ticker)
    else:
        df = get_stock_history(ticker)

    if df is None or df.empty:
        return None

    current_price = float(df.iloc[-1]["Close"])

    results: Dict[str, Any] = {
        "symbol": ticker,
        "current_price": round(current_price, 2),
        "analysis_date": datetime.now().strftime("%Y-%m-%d"),
        "periods": {},
    }

    if not is_crypto:
        # Small delay to avoid Yahoo rate limiting between history and info calls.
        time.sleep(0.15)
        fundamentals = get_stock_fundamentals(ticker)
        results.update(fundamentals)

    # Prefer the history-derived current price for display consistency across
    # the watchlist and performance matrix (Yahoo .info can be missing/"—").
    results["price"] = _fmt_price(current_price)

    latest_date = pd.Timestamp(df.iloc[-1]["Date"])

    for period_name, days_back in PERIODS.items():
        try:
            # Index by calendar days, not trading-day row offsets. Equity daily
            # series skip weekends/holidays, so iloc[-30] is ~6 weeks, not 1 month.
            target_date = latest_date - pd.Timedelta(days=days_back)
            prior = df[df["Date"] <= target_date]
            if prior.empty:
                hist_row = df.iloc[0]
            else:
                hist_row = prior.iloc[-1]

            historical_price = float(hist_row["Close"])
            actual_days = int((latest_date - pd.Timestamp(hist_row["Date"])).days)

            price_change = current_price - historical_price
            percent_change = (price_change / historical_price) * 100 if historical_price else 0

            results["periods"][period_name] = {
                "historical_price": round(historical_price, 2),
                "price_change": round(price_change, 2),
                "percent_change": round(percent_change, 2),
                "actual_days_back": actual_days,
            }
        except (IndexError, KeyError, TypeError, ValueError):
            results["periods"][period_name] = {
                "error": f"Insufficient data for {period_name} analysis"
            }

    return results


def display_performance_analysis(analysis: Dict[str, Any]) -> None:
    """Print a formatted performance summary to stdout."""
    if not analysis:
        print("No analysis data to display")
        return

    print(f"\n📊 Performance Analysis for {analysis['symbol'].upper()}")
    print(f"Current Price: {analysis.get('price', _fmt_price(analysis['current_price']))}")
    print(f"Analysis Date: {analysis['analysis_date']}")
    print("-" * 60)

    for period, data in analysis["periods"].items():
        if "error" in data:
            print(f"{period.replace('_', ' ').title():>12}: {data['error']}")
            continue

        period_label = period.replace("_", " ").title()
        hist_price = data["historical_price"]
        price_change = data["price_change"]
        percent_change = data["percent_change"]

        change_symbol = "+" if price_change >= 0 else ""
        percent_symbol = "+" if percent_change >= 0 else ""

        print(
            f"{period_label:>12}: ${hist_price:>8,.2f} → "
            f"${change_symbol}{price_change:>8,.2f} "
            f"({percent_symbol}{percent_change:>6.2f}%)"
        )


if __name__ == "__main__":
    print("Testing stock performance analysis...")
    stock_analysis = analyze_price_performance("AAPL", category="Stock")
    if stock_analysis:
        display_performance_analysis(stock_analysis)

    print("\nTesting ETF performance analysis...")
    etf_analysis = analyze_price_performance("QQQ", category="ETF")
    if etf_analysis:
        display_performance_analysis(etf_analysis)

    print("\nTesting crypto performance analysis...")
    crypto_analysis = analyze_price_performance("bitcoin", category="Crypto")
    if crypto_analysis:
        display_performance_analysis(crypto_analysis)
