#!/usr/bin/env python3
"""
Data Pre-fetcher for Stock Analysis Matrix
Fetches all asset data and saves to JSON files for Streamlit app consumption.
"""

import json
import csv
import os
import sys
from datetime import datetime
from typing import Dict, List, Any
from data_fetcher import analyze_price_performance
from buy_signals import compute_buy_signals


def load_tickers_from_csv() -> List[Dict[str, Any]]:
    """Load tickers from CSV file."""
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'data_files', 'tickers.csv')
    tickers_data = []
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            
            for row in reader:
                if len(row) >= 2 and row[0].strip() and row[1].strip():
                    asset_name = row[0].strip()
                    ticker = row[1].strip()
                    category = row[2].strip() if len(row) >= 3 and row[2].strip() else None
                    
                    # Determine if it's crypto based on lowercase ticker pattern
                    is_crypto = ticker.islower() and '-' not in ticker
                    
                    # Fall back to crypto/stock/etf inference when category is missing
                    if not category:
                        if is_crypto:
                            category = 'Crypto'
                        elif 'ETF' in asset_name.upper() or 'FUND' in asset_name.upper() or 'TRUST' in asset_name.upper() or 'SHARES' in asset_name.upper():
                            category = 'ETF'
                        else:
                            category = 'Stock'
                    
                    tickers_data.append({
                        'asset_name': asset_name,
                        'ticker': ticker,
                        'is_crypto': is_crypto,
                        'category': category
                    })
    except Exception as e:
        print(f"Error loading tickers: {str(e)}")
        return []
    
    return tickers_data


def fetch_all_asset_data() -> Dict[str, Any]:
    """Fetch performance data for all assets."""
    tickers_data = load_tickers_from_csv()
    
    if not tickers_data:
        print("No ticker data found")
        return {}
    
    results = {
        'fetch_timestamp': datetime.now().isoformat(),
        'total_assets': len(tickers_data),
        'successful_fetches': 0,
        'failed_fetches': 0,
        'assets': {}
    }
    
    print(f"Fetching data for {len(tickers_data)} assets...")
    
    for i, ticker_info in enumerate(tickers_data, 1):
        asset_name = ticker_info['asset_name']
        ticker = ticker_info['ticker']
        is_crypto = ticker_info['is_crypto']
        category = ticker_info.get('category', 'Unknown')
        
        print(f"[{i}/{len(tickers_data)}] Fetching {asset_name} ({ticker}) [{category}]...")
        
        try:
            analysis = analyze_price_performance(ticker, category=category)
            
            if analysis and 'periods' in analysis:
                results['assets'][asset_name] = {
                    'ticker': ticker,
                    'is_crypto': is_crypto,
                    'category': category,
                    'analysis': analysis,
                    'fetch_status': 'success'
                }
                results['successful_fetches'] += 1
                print(f"  ✅ Success: ${analysis['current_price']}")
            else:
                results['assets'][asset_name] = {
                    'ticker': ticker,
                    'is_crypto': is_crypto,
                    'category': category,
                    'analysis': None,
                    'fetch_status': 'failed',
                    'error': 'No analysis data returned'
                }
                results['failed_fetches'] += 1
                print(f"  ❌ Failed: No data returned")
                
        except Exception as e:
            results['assets'][asset_name] = {
                'ticker': ticker,
                'is_crypto': is_crypto,
                'category': category,
                'analysis': None,
                'fetch_status': 'failed',
                'error': str(e)
            }
            results['failed_fetches'] += 1
            print(f"  ❌ Error: {str(e)}")
    
    return results


def attach_buy_summary(data: Dict[str, Any]) -> Dict[str, Any]:
    """Compute and attach the daily buy summary to the cache payload."""
    data['buy_summary'] = compute_buy_signals(data.get('assets', {}))
    return data


def load_data_cache() -> Dict[str, Any]:
    """Load the existing cache file, if present."""
    cache_file = os.path.join(os.path.dirname(__file__), '..', 'data_files', 'asset_data_cache.json')
    with open(cache_file, 'r', encoding='utf-8') as file:
        return json.load(file)


def save_data_cache(data: Dict[str, Any]) -> str:
    """Save fetched data to JSON cache file."""
    cache_dir = os.path.join(os.path.dirname(__file__), '..', 'data_files')
    os.makedirs(cache_dir, exist_ok=True)
    
    cache_file = os.path.join(cache_dir, 'asset_data_cache.json')
    
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Data cache saved to: {cache_file}")
        return cache_file
    except Exception as e:
        print(f"❌ Error saving cache: {str(e)}")
        return ""


def refresh_buy_summary_only() -> None:
    """Recompute buy_summary from the existing cache without refetching prices."""
    print("♻️  Recomputing buy summary from existing cache...")
    data = load_data_cache()
    data = attach_buy_summary(data)
    cache_file = save_data_cache(data)
    counts = data['buy_summary']['counts']
    print(f"  Momentum: {counts['momentum']}")
    print(f"  Pullback: {counts['pullback']}")
    print(f"  Avoid: {counts['avoid']}")
    print(f"  Cache file: {cache_file}")


def main():
    """Main function to fetch and cache all asset data."""
    if '--signals-only' in sys.argv:
        refresh_buy_summary_only()
        print("\n✅ Buy summary refresh completed!")
        return

    print("🚀 Starting asset data pre-fetch process...")
    print("=" * 60)
    
    # Fetch all data
    data = fetch_all_asset_data()
    
    if not data:
        print("❌ No data fetched")
        return

    data = attach_buy_summary(data)
    
    # Save to cache
    cache_file = save_data_cache(data)
    
    if cache_file:
        counts = data['buy_summary']['counts']
        print("\n📊 Fetch Summary:")
        print(f"  Total assets: {data['total_assets']}")
        print(f"  Successful: {data['successful_fetches']}")
        print(f"  Failed: {data['failed_fetches']}")
        print(f"  Success rate: {(data['successful_fetches'] / data['total_assets']) * 100:.1f}%")
        print(f"  Buy signals: momentum={counts['momentum']}, pullback={counts['pullback']}, avoid={counts['avoid']}")
        print(f"  Cache file: {cache_file}")
        print(f"  Timestamp: {data['fetch_timestamp']}")
    
    print("\n✅ Pre-fetch process completed!")


if __name__ == "__main__":
    main()