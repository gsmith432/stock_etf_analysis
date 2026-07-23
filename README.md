# Asset Performance Matrix

A Python toolkit and Streamlit dashboard for analyzing price performance of stocks, ETFs, and cryptocurrencies over multiple time periods.

## Overview

This repository fetches historical market data from public APIs (Yahoo Finance via `yfinance` for stocks/ETFs and CoinGecko for crypto), caches the results, and serves them through a fast, interactive Streamlit dashboard. The dashboard tracks 120 high-growth assets—50 stocks, 50 ETFs, and 20 cryptocurrencies—visualizing current price and percentage change across selectable periods in a color-coded heatmap matrix, plus a full watchlist with stock fundamentals.

## Features

- **Multi-Asset Support**: Analyze stocks, ETFs, and cryptocurrencies from a single asset list.
- **Performance Heatmap**: Color-coded matrix showing percent change over 7D, 14D, 1M, 3M, 6M, 1Y, and 2Y.
- **Interactive Filtering**: Filter by category and select individual assets in the sidebar.
- **Summary Statistics**: Aggregate average change, average gain, and average loss across selected assets and time periods.
- **Pre-fetched Data Cache**: Fetch data once and store it locally for fast dashboard rendering.
- **Ticker Management**: Helper script to update the asset list and backfill missing tickers.

## Project Structure

```
Claude_Code_Stock_Analysis/
├── app/
│   ├── streamlit_app.py        # Main Streamlit dashboard
│   ├── streamlit_app_old.py    # Previous version of the dashboard
│   └── README.md               # App-specific documentation
├── code/
│   ├── data_fetcher.py         # Yahoo Finance / CoinGecko fetchers and analysis logic
│   ├── data_prefetcher.py      # Batch fetch all 120 assets and cache results
│   ├── scheduler.py            # Daily 10 AM refresh scheduler
│   ├── ticker_updater.py       # Maintain / update data_files/tickers.csv
│   └── example_usage.py        # Example analysis output without API calls
├── scripts/
│   ├── run_daily_refresh.sh    # One-shot cron script for daily refresh
│   └── update_watchlist.py     # Updates the Canvas watchlist with live data
├── data_files/
│   ├── tickers.csv             # Asset names, tickers, and categories
│   └── asset_data_cache.json   # Cached API results (generated after prefetch)
├── requirements.txt            # Python dependencies
├── start_app.sh                # One-command setup / launch script
└── README.md                   # This file
```

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Fetch asset data

```bash
python code/data_prefetcher.py
```

This reads `data_files/tickers.csv`, fetches historical prices for each asset, and saves the results to `data_files/asset_data_cache.json`.

### 3. Launch the dashboard

```bash
streamlit run app/streamlit_app.py
```

Then open your browser at `http://localhost:8501`.

Alternatively, run the convenience script from the project root:

```bash
./start_app.sh
```

`start_app.sh` installs dependencies, checks whether the cached data is already fresh for the day, and starts the app. Data is fetched at most once per day at or after 10:00 AM America/New_York time (EST/EDT).

## Configuration

### Asset list

Edit `data_files/tickers.csv` to add or remove assets. The file uses the following columns:

| Column    | Description                                          |
|-----------|------------------------------------------------------|
| `Asset`   | Display name of the asset                            |
| `Ticker`  | Stock/ETF ticker symbol or lowercase crypto identifier |
| `Category`| One of `Stock`, `ETF`, or `Crypto`                   |

Example:

```csv
Asset,Ticker,Category
Apple,AAPL,Stock
Bitcoin,bitcoin,Crypto
SPDR S&P 500 ETF,SPY,ETF
```

### API keys

- **Stocks & ETFs**: No API key required; data is fetched from Yahoo Finance via `yfinance`.
- **Crypto**: The public CoinGecko API does not require a key, but it has a rate limit. For more reliable daily refreshes with 20 cryptos, consider signing up for a free CoinGecko API key and setting it in the environment:

  ```bash
  export COINGECKO_API_KEY="your_coingecko_api_key"
  ```

## Usage

1. In the Streamlit sidebar, choose one or more **Asset Categories** (Stocks, ETFs, Crypto).
2. Select the individual **Assets** you want to compare.
3. Choose the **Time Periods** to display.
4. View the heatmap matrix and summary statistics.
5. Click **Refresh Data** or run `python code/data_prefetcher.py` to update the cached data.

## Color Scale

Period cells are shaded based on percentage change:

- **Green**: Positive change
- **Red**: Negative change
- **Neutral**: Near zero change
- **Gray**: Missing or unavailable data

## Scripts Reference

| Script | Purpose |
|--------|---------|
| `code/data_prefetcher.py` | Batch fetch all assets and write `data_files/asset_data_cache.json` |
| `code/data_fetcher.py` | Core API fetching and price-performance analysis functions |
| `code/ticker_updater.py` | Find and add missing tickers in `data_files/tickers.csv` |
| `code/example_usage.py` | Print sample analysis output without calling live APIs |
| `app/streamlit_app.py` | Run the interactive Streamlit dashboard |
| `start_app.sh` | Install dependencies, fetch data once daily at 10 AM EST if needed, and start the app |

## Data Sources

- **Stocks & ETFs**: [Yahoo Finance](https://finance.yahoo.com) via the `yfinance` Python library
- **Crypto**: [CoinGecko API](https://www.coingecko.com/en/api)

## Daily Refresh

A built-in scheduler runs the data refresh once a day at 10:00 AM system time:

```bash
python3 code/scheduler.py
```

For a production-style cron job, use the included shell script:

```bash
# Add this to your crontab (runs at 10:00 AM EST daily)
0 10 * * * /Users/gabe/Desktop/DS_Projects/Claude_Code_Stock_Analysis/scripts/run_daily_refresh.sh
```

The refresh pulls ~120 assets from Yahoo Finance and CoinGecko and writes the results to `data_files/asset_data_cache.json`.

## Notes

- Data availability depends on the upstream APIs. Some periods may show `No Data` if historical prices are unavailable.
- The dashboard reads from the pre-fetched cache, so remember to re-run the pre-fetcher to refresh the data.
- The default Twelve Data key may be rate-limited; using your own key is recommended for regular use.

## License

This project is for educational and personal use. Please ensure your use of the third-party APIs complies with their respective terms of service.
