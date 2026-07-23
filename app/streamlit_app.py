import streamlit as st
import pandas as pd
import csv
import sys
import os
import json
import subprocess

# Add the project root directory to sys.path to import from code folder
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Period configuration shared across the dashboard
PERIOD_CONFIG = {
    '7D': {'key': '7_day', 'days': 7},
    '14D': {'key': '14_day', 'days': 14},
    '1M': {'key': '1_month', 'days': 30},
    '3M': {'key': '3_month', 'days': 90},
    '6M': {'key': '6_month', 'days': 180},
    '1Y': {'key': '1_year', 'days': 365},
}
# Note: 2-year history is omitted because CoinGecko's free tier limits crypto
# market-chart history to 365 days.

DEFAULT_PERIODS = ['1M', '3M', '6M', '1Y']


def load_cached_data():
    """Load pre-fetched asset data from cache file."""
    cache_path = os.path.join(os.path.dirname(__file__), '..', 'data_files', 'asset_data_cache.json')

    try:
        with open(cache_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        return data
    except FileNotFoundError:
        st.error("No cached data found. Please run the data pre-fetcher first.")
        st.code("python code/data_prefetcher.py")
        return None
    except Exception as e:
        st.error(f"Error loading cached data: {str(e)}")
        return None


@st.cache_data
def load_category_mapping():
    """Load the official asset-name/ticker-to-category mapping from tickers.csv."""
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'data_files', 'tickers.csv')
    mapping = {}
    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader)  # Skip header
            for row in reader:
                if len(row) >= 3 and row[0].strip() and row[1].strip():
                    asset_name = row[0].strip()
                    ticker = row[1].strip()
                    category = row[2].strip()
                    mapping[asset_name] = category
                    mapping[ticker] = category
    except Exception:
        pass
    return mapping


def infer_category(asset_name, asset_data, category_mapping):
    """Infer asset category from cached data when not explicitly stored."""
    if 'category' in asset_data:
        return asset_data['category']

    if asset_name in category_mapping:
        return category_mapping[asset_name]

    ticker = asset_data.get('ticker', '')
    if ticker in category_mapping:
        return category_mapping[ticker]

    if asset_data.get('is_crypto', False):
        return 'Crypto'

    if '-' in ticker or ticker.upper().endswith('USD'):
        return 'Crypto'

    name_upper = asset_name.upper()
    if any(keyword in name_upper for keyword in ['ETF', 'FUND', 'TRUST', 'SHARES']):
        return 'ETF'

    return 'Stock'


def interpolate_period_style(value):
    """Return CSS for a period cell based on its percent change."""
    if pd.isna(value):
        return 'background-color: #e9ecef; color: #6c757d;'

    # Clamp to +/- 30% for the color scale
    clamped = max(-30, min(30, value))
    ratio = clamped / 30.0

    neutral = (248, 249, 250)
    green = (212, 237, 218)
    red = (248, 215, 218)

    if ratio >= 0:
        r = int(neutral[0] + (green[0] - neutral[0]) * ratio)
        g = int(neutral[1] + (green[1] - neutral[1]) * ratio)
        b = int(neutral[2] + (green[2] - neutral[2]) * ratio)
        text_color = '#155724'
    else:
        ratio = -ratio
        r = int(neutral[0] + (red[0] - neutral[0]) * ratio)
        g = int(neutral[1] + (red[1] - neutral[1]) * ratio)
        b = int(neutral[2] + (red[2] - neutral[2]) * ratio)
        text_color = '#721c24'

    return f'background-color: #{r:02x}{g:02x}{b:02x}; color: {text_color}; font-weight: 500;'


def style_period_column(series):
    """Apply heatmap styling to a period column."""
    return [interpolate_period_style(v) for v in series]


def format_current_cell(value):
    """Format the current price cell for display."""
    if pd.isna(value):
        return 'No Data'
    return f'${value:,.2f}'


def format_period_cell(value):
    """Format a period cell for display."""
    if pd.isna(value):
        return 'No Data'
    return f'{value:+.2f}%'


def build_matrix(cached_data, selected_assets, selected_period_labels):
    """Build a DataFrame and styled DataFrame for the performance matrix."""
    period_keys = [PERIOD_CONFIG[label]['key'] for label in selected_period_labels]

    rows = []
    for asset_name in selected_assets:
        asset_data = cached_data['assets'].get(asset_name, {})
        analysis = asset_data.get('analysis')

        if not analysis or 'periods' not in analysis:
            row = {'Asset': asset_name}
            row['Current'] = float('nan')
            for label in selected_period_labels:
                row[label] = float('nan')
            rows.append(row)
            continue

        row = {'Asset': asset_name}
        row['Current'] = float(analysis.get('current_price', float('nan')))

        for label, key in zip(selected_period_labels, period_keys):
            period_data = analysis['periods'].get(key, {})
            if 'error' in period_data:
                row[label] = float('nan')
            else:
                row[label] = float(period_data.get('percent_change', 0))

        rows.append(row)

    df = pd.DataFrame(rows)
    if df.empty:
        return df, None

    column_order = ['Asset', 'Current'] + selected_period_labels
    df = df[column_order]

    styler = df.style \
        .format(format_current_cell, na_rep='No Data', subset=['Current']) \
        .format(format_period_cell, na_rep='No Data', subset=selected_period_labels) \
        .apply(style_period_column, subset=selected_period_labels) \
        .set_properties(**{'text-align': 'center'}) \
        .set_properties(subset=['Asset'], **{'text-align': 'left', 'font-weight': 'bold'})

    return df, styler


def compute_summary(df, period_labels):
    """Compute summary statistics from the matrix DataFrame."""
    values = []
    for label in period_labels:
        values.extend(df[label].dropna().tolist())

    if not values:
        return None, None, None

    avg_change = sum(values) / len(values)
    gains = [v for v in values if v > 0]
    losses = [v for v in values if v < 0]

    avg_gain = sum(gains) / len(gains) if gains else 0
    avg_loss = sum(losses) / len(losses) if losses else 0

    return avg_change, avg_gain, avg_loss


def create_performance_matrix(cached_data):
    """Create and display the performance matrix."""
    st.header('Performance Matrix')
    st.write('Performance analysis across different time periods')

    category_mapping = load_category_mapping()

    # Group successfully fetched assets by inferred category
    assets_by_category = {}
    available_assets = []
    for name, data in cached_data['assets'].items():
        if data.get('fetch_status') != 'success':
            continue
        category = infer_category(name, data, category_mapping)
        assets_by_category.setdefault(category, []).append(name)
        available_assets.append(name)

    if not available_assets:
        st.error('No successfully fetched asset data available.')
        st.info('Run the data pre-fetcher to get fresh data:')
        st.code('python code/data_prefetcher.py')
        return

    # Sidebar controls
    all_period_labels = list(PERIOD_CONFIG.keys())
    selected_periods = st.sidebar.multiselect(
        'Time Periods',
        options=all_period_labels,
        default=[p for p in DEFAULT_PERIODS if p in all_period_labels]
    )

    if not selected_periods:
        st.warning('Please select at least one time period.')
        return

    # Asset view toggle buttons (individual views for each asset type)
    CATEGORY_LABELS = {
        'Stock': 'Stocks',
        'ETF': 'ETFs',
        'Crypto': 'Crypto',
    }
    # Order categories as requested: Stocks, ETFs, Crypto
    ordered_categories = [cat for cat in ['Stock', 'ETF', 'Crypto'] if cat in assets_by_category]
    for cat in sorted(assets_by_category.keys()):
        if cat not in ordered_categories:
            ordered_categories.append(cat)

    view_options = ['All'] + [CATEGORY_LABELS.get(cat, cat) for cat in ordered_categories]
    selected_view = st.segmented_control(
        'Select asset view',
        options=view_options,
        default='All',
        selection_mode='single',
        label_visibility='collapsed'
    )

    label_to_category = {v: k for k, v in CATEGORY_LABELS.items()}
    if selected_view == 'All' or selected_view is None:
        selected_categories = ordered_categories
    else:
        selected_categories = [label_to_category.get(selected_view, selected_view)]

    filtered_assets = []
    for category in selected_categories:
        filtered_assets.extend(sorted(assets_by_category[category]))

    if not filtered_assets:
        st.warning('No assets match the selected view.')
        return

    selected_assets = st.multiselect(
        'Select individual assets',
        options=filtered_assets,
        default=filtered_assets
    )

    if not selected_assets:
        st.warning('Please select at least one asset to analyze.')
        return

    # Build and display the heatmap matrix
    df, styled_df = build_matrix(cached_data, selected_assets, selected_periods)

    if df.empty or styled_df is None:
        st.error('No data could be retrieved for the selected assets.')
        return

    st.subheader('Performance Matrix')
    st.dataframe(styled_df, use_container_width=True, hide_index=True)

    # Summary statistics
    st.subheader('Summary')
    avg_change, avg_gain, avg_loss = compute_summary(df, selected_periods)

    if avg_change is not None:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric('Average Change', f'{avg_change:+.2f}%')
        with col2:
            st.metric('Average Gain', f'+{avg_gain:.2f}%' if avg_gain != 0 else '0.00%')
        with col3:
            st.metric('Average Loss', f'{avg_loss:.2f}%' if avg_loss != 0 else '0.00%')
    else:
        st.info('No data available for summary statistics.')


def create_watchlist(cached_data):
    """Display the full 120-asset watchlist with current price and fundamentals."""
    st.header('Growth Watchlist')
    st.write(
        'Snapshot of the 50 high-growth stocks, 50 growth ETFs, and 20 cryptocurrencies. '
        'For stocks, market cap, revenue, and net income are shown when available.'
    )

    category_mapping = load_category_mapping()

    rows = []
    for asset_name, data in cached_data['assets'].items():
        analysis = data.get('analysis') or {}
        category = data.get('category', infer_category(asset_name, data, category_mapping))
        rows.append({
            'Asset': asset_name,
            'Ticker': data.get('ticker', ''),
            'Category': category,
            'Price': analysis.get('price', format_current_cell(analysis.get('current_price'))),
            'Market Cap': analysis.get('market_cap', '—'),
            'Revenue': analysis.get('revenue', '—'),
            'Net Income': analysis.get('net_income', '—'),
        })

    df = pd.DataFrame(rows)
    if df.empty:
        st.warning('No assets found in the cache.')
        return

    categories = sorted(df['Category'].unique())
    selected_categories = st.multiselect(
        'Filter by category',
        options=categories,
        default=categories
    )
    df = df[df['Category'].isin(selected_categories)].reset_index(drop=True)

    st.dataframe(df, use_container_width=True, hide_index=True)

    st.caption(f"Total assets: {len(df)}  |  Data sources: Yahoo Finance (stocks/ETFs), CoinGecko (crypto)")


def run_prefetcher():
    """Run the data pre-fetcher and reload the dashboard."""
    with st.spinner('Refreshing data from Yahoo Finance and CoinGecko...'):
        try:
            result = subprocess.run(
                ['python3', 'code/data_prefetcher.py'],
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=600,
            )
            if result.returncode == 0:
                st.success('Data refreshed successfully.')
                st.rerun()
            else:
                st.error('Refresh failed.')
                st.code(result.stderr)
        except Exception as e:
            st.error(f'Error running refresh: {str(e)}')


def main():
    """Main Streamlit app function."""
    st.set_page_config(
        page_title='Asset Performance Matrix',
        page_icon='📊',
        layout='wide'
    )

    st.markdown("""
    <style>
    .stButton > button {
        width: 100%;
    }
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
    """, unsafe_allow_html=True)

    st.title('Asset Performance Matrix')
    st.caption('Data sources: Yahoo Finance (stocks/ETFs) and CoinGecko (crypto)')

    if st.sidebar.button('Refresh Data', help='Fetch latest prices and fundamentals'):
        run_prefetcher()

    cached_data = load_cached_data()
    if not cached_data:
        return

    # Cache metadata
    fetch_time = pd.to_datetime(cached_data['fetch_timestamp']).strftime('%Y-%m-%d %H:%M:%S')
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric('Data Last Updated', fetch_time)
    with col2:
        st.metric('Total Assets', cached_data['total_assets'])
    with col3:
        success_rate = (cached_data['successful_fetches'] / cached_data['total_assets']) * 100
        st.metric('Success Rate', f'{success_rate:.1f}%')

    tab1, tab2 = st.tabs(['Performance Matrix', 'Growth Watchlist'])

    with tab1:
        create_performance_matrix(cached_data)

    with tab2:
        create_watchlist(cached_data)

    st.markdown('---')
    st.markdown('**Note:** Green = positive change, Red = negative change.')
    st.markdown('*Data is pre-fetched and cached for better performance.*')


if __name__ == '__main__':
    main()
