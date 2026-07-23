# Asset Performance Matrix - Streamlit App

A Streamlit web application that displays asset performance analysis in a heatmap-style matrix.

## Features

- **Heatmap Matrix**: Compare assets across selectable time periods with a color-coded background scale.
- **Category Filtering**: Filter assets by category - Stocks, ETFs, and Crypto.
- **Multi-Asset Selection**: Choose which assets to analyze from the filtered list.
- **Selectable Time Periods**: Toggle periods from 7D, 14D, 1M, 3M, 6M, 1Y, and 2Y.
- **Summary Statistics**: Average change, average gain, and average loss across selected assets and periods.
- **Pre-fetched Data**: Data is fetched once and cached for fast dashboard rendering.

## Color Scale

Period cells are colored along a diverging scale:

- **Green background**: Positive percentage change
- **Red background**: Negative percentage change
- **Neutral background**: Near zero change
- **Gray background**: Missing or unavailable data

## Setup

1. Install dependencies:

```bash
pip install -r ../requirements.txt
```

2. Pre-fetch the asset data:

```bash
python ../code/data_prefetcher.py
```

3. Run the Streamlit app:

```bash
streamlit run streamlit_app.py
```

4. Open your browser to `http://localhost:8501`.

Alternatively, run the startup script from the project root:

```bash
./start_app.sh
```

## Usage

1. Use the **sidebar** to choose one or more **Asset Categories**.
2. Select individual **Assets** from the filtered list.
3. Choose the **Time Periods** you want to compare.
4. View the heatmap matrix showing the current price and percentage changes for each selected period.
5. Review the summary statistics below the matrix.
6. Run the data pre-fetcher again to refresh the cached data.

## Asset Categories

Assets are classified in `../data_files/tickers.csv` as one of:

- `Stock` - Individual company equities
- `ETF` - Exchange-traded funds and trusts
- `Crypto` - Cryptocurrencies

## Matrix Format

Each period cell shows the percentage change for that asset over the selected period. The **Current** column shows the latest available price.

Example period cell:

```
+14.80%
```

## Data Sources

- **Stocks & ETFs**: Yahoo Finance via `yfinance`
- **Crypto**: CoinGecko API
- **Asset List**: `../data_files/tickers.csv`

## Notes

- Data availability depends on API status.
- Some periods may show "No Data" if historical data is unavailable.
- The dashboard reads from a pre-fetched cache. Run the data pre-fetcher to update the data.
