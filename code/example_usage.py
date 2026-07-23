from data_fetcher import analyze_price_performance, display_performance_analysis

def main():
    """
    Example usage of the price performance analysis functions.
    """
    
    # Test with crypto (using sample data structure for demo)
    print("=== CRYPTO PERFORMANCE ANALYSIS EXAMPLE ===")
    
    # Create sample analysis result for demonstration
    sample_crypto_analysis = {
        'symbol': 'bitcoin',
        'current_price': 118000.00,
        'analysis_date': '2025-07-28',
        'periods': {
            '7_day': {
                'historical_price': 117482.47,
                'price_change': 517.53,
                'percent_change': 0.44,
                'actual_days_back': 7
            },
            '14_day': {
                'historical_price': 115000.00,
                'price_change': 3000.00,
                'percent_change': 2.61,
                'actual_days_back': 14
            },
            '1_month': {
                'historical_price': 110000.00,
                'price_change': 8000.00,
                'percent_change': 7.27,
                'actual_days_back': 30
            },
            '3_month': {
                'historical_price': 95000.00,
                'price_change': 23000.00,
                'percent_change': 24.21,
                'actual_days_back': 90
            },
            '6_month': {
                'historical_price': 80000.00,
                'price_change': 38000.00,
                'percent_change': 47.50,
                'actual_days_back': 180
            },
            '1_year': {
                'historical_price': 65000.00,
                'price_change': 53000.00,
                'percent_change': 81.54,
                'actual_days_back': 365
            },
            '2_year': {
                'historical_price': 45000.00,
                'price_change': 73000.00,
                'percent_change': 162.22,
                'actual_days_back': 730
            }
        }
    }
    
    display_performance_analysis(sample_crypto_analysis)
    
    print("\n" + "="*70)
    
    # Test with stock (using sample data structure for demo)
    print("=== STOCK PERFORMANCE ANALYSIS EXAMPLE ===")
    
    sample_stock_analysis = {
        'symbol': 'AAPL',
        'current_price': 195.89,
        'analysis_date': '2025-07-28',
        'periods': {
            '7_day': {
                'historical_price': 193.45,
                'price_change': 2.44,
                'percent_change': 1.26,
                'actual_days_back': 7
            },
            '14_day': {
                'historical_price': 188.22,
                'price_change': 7.67,
                'percent_change': 4.08,
                'actual_days_back': 14
            },
            '1_month': {
                'historical_price': 180.50,
                'price_change': 15.39,
                'percent_change': 8.53,
                'actual_days_back': 30
            },
            '3_month': {
                'historical_price': 175.25,
                'price_change': 20.64,
                'percent_change': 11.78,
                'actual_days_back': 90
            },
            '6_month': {
                'historical_price': 165.80,
                'price_change': 30.09,
                'percent_change': 18.15,
                'actual_days_back': 180
            },
            '1_year': {
                'historical_price': 155.60,
                'price_change': 40.29,
                'percent_change': 25.90,
                'actual_days_back': 365
            },
            '2_year': {
                'historical_price': 142.30,
                'price_change': 53.59,
                'percent_change': 37.67,
                'actual_days_back': 730
            }
        }
    }
    
    display_performance_analysis(sample_stock_analysis)
    
    print("\n" + "="*70)
    print("To use with real data (when APIs are working):")
    print("crypto_analysis = analyze_price_performance('bitcoin', is_crypto=True)")
    print("stock_analysis = analyze_price_performance('AAPL', is_crypto=False)")
    print("display_performance_analysis(analysis)")

if __name__ == "__main__":
    main()