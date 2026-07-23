import requests
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import os


def get_daily_stock_data(ticker: str, days: int = 30) -> Optional[pd.DataFrame]:
    """
    Fetch daily stock data from Twelve Data API.
    Handles API limits and errors gracefully.
    
    Args:
        ticker (str): Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
        days (int): Number of days of historical data to fetch (default: 30)
        
    Returns:
        pd.DataFrame: DataFrame with OHLCV data, or None if error
    """
    try:
        # Use provided API key if no environment variable is set
        api_key = os.getenv('TWELVE_DATA_API_KEY', 'cd89a50de3c9412aadb8bdcc72cdd15f')
        
        # Calculate appropriate outputsize (Twelve Data max is 5000)
        outputsize = min(days + 50, 5000)  # Buffer for weekends/holidays
        
        url = "https://api.twelvedata.com/time_series"
        params = {
            'symbol': ticker,
            'interval': '1day',
            'outputsize': outputsize,
        'apikey': api_key
        }
        
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        
        # Check for API errors
        if 'status' in data and data['status'] == 'error':
            print(f"API Error for {ticker}: {data.get('message', 'Unknown error')}")
            return None
        
        if 'values' not in data or not data['values']:
            print(f"No data returned for ticker: {ticker}")
            return None
        
        # Convert to DataFrame
        values = data['values']
        df_data = []
        
        for item in values:
            try:
                df_data.append({
                    'Date': pd.to_datetime(item['datetime']),
                    'Open': float(item['open']),
                    'High': float(item['high']),
                    'Low': float(item['low']),
                    'Close': float(item['close']),
                    'Volume': int(item.get('volume', 0)) if item.get('volume') else 0,
                    'Ticker': ticker
                })
            except (ValueError, KeyError) as e:
                continue
        
        if not df_data:
            print(f"No valid data points for ticker: {ticker}")
            return None
        
        df = pd.DataFrame(df_data)
        df = df.sort_values('Date').reset_index(drop=True)
        
        # Get most recent data up to requested days
        df = df.tail(min(days, len(df)))
        
        return df
        
    except requests.exceptions.RequestException as e:
        print(f"Network error fetching stock data for {ticker}: {str(e)}")
        return None
    except Exception as e:
        print(f"Error fetching stock data for {ticker}: {str(e)}")
        return None


def get_daily_crypto_data(crypto_symbol: str, days: int = 30) -> Optional[pd.DataFrame]:
    """
    Fetch daily cryptocurrency data from Coinbase Pro API.
    
    Args:
        crypto_symbol (str): Crypto trading pair symbol (e.g., 'BTC-USD', 'ETH-USD')
        days (int): Number of days of historical data to fetch (default: 30)
        
    Returns:
        pd.DataFrame: DataFrame with price data, or None if error
    """
    try:
        url = f"https://api.exchange.coinbase.com/products/{crypto_symbol}/candles"
        params = {
            'granularity': 86400  # 1 day in seconds (gets recent ~350 days)
        }
        
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        
        if not data:
            print(f"No data returned for crypto: {crypto_symbol}")
            return None
        
        # Coinbase Pro returns: [timestamp, low, high, open, close, volume]
        df_data = []
        for candle in data:
            timestamp, low, high, open_price, close, volume = candle
            
            df_data.append({
                'Date': pd.to_datetime(timestamp, unit='s'),
                'Open': float(open_price),
                'High': float(high),
                'Low': float(low),
                'Price': float(close),  # Use close as the main price
                'Volume': float(volume),
                'Crypto_Symbol': crypto_symbol
            })
        
        if not df_data:
            print(f"No valid data points for crypto: {crypto_symbol}")
            return None
        
        df = pd.DataFrame(df_data)
        df = df.sort_values('Date').reset_index(drop=True)
        
        # Get most recent data up to requested days
        df = df.tail(min(days, len(df)))
        
        return df
        
    except requests.exceptions.RequestException as e:
        print(f"Network error fetching crypto data for {crypto_symbol}: {str(e)}")
        return None
    except Exception as e:
        print(f"Error fetching crypto data for {crypto_symbol}: {str(e)}")
        return None


def analyze_price_performance(symbol: str, is_crypto: bool = False) -> Optional[Dict[str, Any]]:
    """
    Analyze price performance over multiple time periods.
    
    Args:
        symbol (str): Stock ticker or crypto ID
        is_crypto (bool): True for crypto, False for stock
        
    Returns:
        Dict with price and percentage changes for each time period
    """
    try:
        # Define time periods in days
        periods = {
            '7_day': 7,
            '14_day': 14,
            '1_month': 30,
            '3_month': 90,
            '6_month': 180,
            '1_year': 365,
            '2_year': 730
        }
        
        # Get extended data to cover all periods
        max_days = max(periods.values()) + 30  # Buffer for weekends/holidays
        
        if is_crypto:
            # Convert common crypto names to Coinbase Pro trading pairs
            crypto_pairs = {
                'bitcoin': 'BTC-USD',
                'ethereum': 'ETH-USD', 
                'solana': 'SOL-USD',
                'ripple': 'XRP-USD',
                'dogecoin': 'DOGE-USD'
            }
            crypto_symbol = crypto_pairs.get(symbol.lower(), f"{symbol.upper()}-USD")
            data = get_daily_crypto_data(crypto_symbol, days=max_days)
            price_col = 'Price'
        else:
            data = get_daily_stock_data(symbol, days=max_days)
            price_col = 'Close'
        
        if data is None or data.empty:
            print(f"No data available for {symbol}")
            return None
        
        # Get current price (most recent)
        if is_crypto:
            current_price = data.iloc[-1]['Price']
        else:
            current_price = data.iloc[-1]['Close']
        
        results = {
            'symbol': symbol,
            'current_price': round(current_price, 2),
            'analysis_date': datetime.now().strftime('%Y-%m-%d'),
            'periods': {}
        }
        
        # Calculate changes for each period
        for period_name, days_back in periods.items():
            try:
                # Find price from days_back ago (or closest available)
                if len(data) <= days_back:
                    # Use oldest available data if not enough history
                    historical_price = data.iloc[0][price_col]
                    actual_days = len(data) - 1
                else:
                    historical_price = data.iloc[-(days_back + 1)][price_col]
                    actual_days = days_back
                
                # Calculate changes
                price_change = current_price - historical_price
                percent_change = (price_change / historical_price) * 100
                
                results['periods'][period_name] = {
                    'historical_price': round(historical_price, 2),
                    'price_change': round(price_change, 2),
                    'percent_change': round(percent_change, 2),
                    'actual_days_back': actual_days
                }
                
            except (IndexError, KeyError) as e:
                results['periods'][period_name] = {
                    'error': f"Insufficient data for {period_name} analysis"
                }
        
        return results
        
    except Exception as e:
        print(f"Error analyzing {symbol}: {str(e)}")
        return None


def display_performance_analysis(analysis: Dict[str, Any]) -> None:
    """
    Display formatted performance analysis results.
    """
    if not analysis:
        print("No analysis data to display")
        return
    
    print(f"\n📊 Performance Analysis for {analysis['symbol'].upper()}")
    print(f"Current Price: ${analysis['current_price']:,.2f}")
    print(f"Analysis Date: {analysis['analysis_date']}")
    print("-" * 60)
    
    for period, data in analysis['periods'].items():
        if 'error' in data:
            print(f"{period.replace('_', ' ').title():>12}: {data['error']}")
            continue
            
        period_label = period.replace('_', ' ').title()
        hist_price = data['historical_price']
        price_change = data['price_change']
        percent_change = data['percent_change']
        
        # Format with colors for positive/negative changes
        change_symbol = "+" if price_change >= 0 else ""
        percent_symbol = "+" if percent_change >= 0 else ""
        
        print(f"{period_label:>12}: ${hist_price:>8,.2f} → ${change_symbol}{price_change:>8,.2f} ({percent_symbol}{percent_change:>6.2f}%)")


if __name__ == "__main__":
    # Example usage
    print("Testing stock performance analysis...")
    stock_analysis = analyze_price_performance("AAPL", is_crypto=False)
    if stock_analysis:
        display_performance_analysis(stock_analysis)
    
    print("\nTesting crypto performance analysis...")
    crypto_analysis = analyze_price_performance("bitcoin", is_crypto=True)
    if crypto_analysis:
        display_performance_analysis(crypto_analysis)