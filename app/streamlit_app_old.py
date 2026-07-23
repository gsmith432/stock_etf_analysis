import streamlit as st
import pandas as pd
import sys
import os

# Add the project root directory to sys.path to import from code folder
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

import json

def load_cached_data():
    """Load pre-fetched asset data from cache file."""
    cache_path = os.path.join(os.path.dirname(__file__), '..', 'data_files', 'asset_data_cache.json')
    
    try:
        with open(cache_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        return data
    except FileNotFoundError:
        st.error("❌ No cached data found. Please run the data pre-fetcher first.")
        st.code("python code/data_prefetcher.py")
        return None
    except Exception as e:
        st.error(f"Error loading cached data: {str(e)}")
        return None

def get_color_style(percent_change):
    """Return CSS style based on percentage change."""
    if percent_change >= 10:
        return "background-color: #28a745; color: white;"  # Green
    elif percent_change <= -10:
        return "background-color: #dc3545; color: white;"  # Red
    else:
        return "background-color: #f8f9fa; color: black;"  # Light gray

def create_performance_matrix():
    """Create and display the performance matrix."""
    st.title("📊 Asset Performance Matrix")
    st.write("Performance analysis across different time periods")
    
    # Load cached data
    cached_data = load_cached_data()
    
    if not cached_data:
        return
    
    # Display cache info
    fetch_time = pd.to_datetime(cached_data['fetch_timestamp']).strftime('%Y-%m-%d %H:%M:%S')
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Data Last Updated", fetch_time)
    with col2:
        st.metric("Total Assets", cached_data['total_assets'])
    with col3:
        st.metric("Success Rate", f"{(cached_data['successful_fetches'] / cached_data['total_assets']) * 100:.1f}%")
    
    # Get available assets
    available_assets = [name for name, data in cached_data['assets'].items() 
                       if data['fetch_status'] == 'success']
    
    if not available_assets:
        st.error("No successfully fetched asset data available.")
        return
    
    # Create asset selection
    selected_assets = st.multiselect(
        "Select Assets to Analyze",
        options=available_assets,
        default=available_assets[:5] if len(available_assets) >= 5 else available_assets
    )
    
    if not selected_assets:
        st.warning("Please select at least one asset to analyze.")
        return
    
    # Time periods for analysis
    time_periods = ['7_day', '14_day', '1_month', '3_month', '6_month', '1_year', '2_year']
    period_labels = ['7D', '14D', '1M', '3M', '6M', '1Y', '2Y']
    
    # Create matrix data (no API calls needed - data is pre-fetched)
    matrix_data = []
    
    for asset_name in selected_assets:
        asset_data = cached_data['assets'][asset_name]
        analysis = asset_data['analysis']
        
        if analysis and 'periods' in analysis:
            row_data = {'Asset': asset_name}
            
            for j, period in enumerate(time_periods):
                if period in analysis['periods']:
                    period_data = analysis['periods'][period]
                    if 'error' not in period_data:
                        price_change = period_data['price_change']
                        percent_change = period_data['percent_change']
                        
                        # Format display text
                        if price_change >= 0:
                            display_text = f"+${price_change:,.2f}\n(+{percent_change:.2f}%)"
                        else:
                            display_text = f"${price_change:,.2f}\n({percent_change:.2f}%)"
                        
                        row_data[period_labels[j]] = {
                            'display': display_text,
                            'percent': percent_change,
                            'price': price_change
                        }
                    else:
                        row_data[period_labels[j]] = {
                            'display': 'No Data',
                            'percent': 0,
                            'price': 0
                        }
                else:
                    row_data[period_labels[j]] = {
                        'display': 'No Data',
                        'percent': 0,
                        'price': 0
                    }
            
            matrix_data.append(row_data)
        else:
            # Add row with no data
            row_data = {'Asset': asset_name}
            for label in period_labels:
                row_data[label] = {
                    'display': 'Cache Error',
                    'percent': 0,
                    'price': 0
                }
            matrix_data.append(row_data)
    
    # Display matrix
    if matrix_data:
        st.subheader("Performance Matrix")
        
        # Create HTML table with styling
        html_table = """
            <style>
            .performance-matrix {
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
                font-family: Arial, sans-serif;
            }
            .performance-matrix th, .performance-matrix td {
                border: 1px solid #ddd;
                padding: 12px;
                text-align: center;
                vertical-align: middle;
            }
            .performance-matrix th {
                background-color: #f2f2f2;
                font-weight: bold;
            }
            .performance-matrix td {
                white-space: pre-line;
                font-size: 12px;
                line-height: 1.3;
            }
            .asset-name {
                background-color: #e9ecef;
                font-weight: bold;
                text-align: left !important;
                min-width: 200px;
            }
            </style>
            <table class="performance-matrix">
            <thead>
                <tr>
                    <th class="asset-name">Asset</th>
            """
            
            for label in period_labels:
                html_table += f"<th>{label}</th>"
            
            html_table += "</tr></thead><tbody>"
            
            for row in matrix_data:
                html_table += "<tr>"
                html_table += f'<td class="asset-name">{row["Asset"]}</td>'
                
                for label in period_labels:
                    cell_data = row[label]
                    style = get_color_style(cell_data['percent'])
                    html_table += f'<td style="{style}">{cell_data["display"]}</td>'
                
                html_table += "</tr>"
            
            html_table += "</tbody></table>"
            
            st.markdown(html_table, unsafe_allow_html=True)
            
            # Summary statistics
            st.subheader("Summary")
            col1, col2, col3 = st.columns(3)
            
            # Calculate averages across all assets and periods
            all_changes = []
            positive_changes = []
            negative_changes = []
            
            for row in matrix_data:
                for label in period_labels:
                    percent = row[label]['percent']
                    if percent != 0:  # Exclude no-data entries
                        all_changes.append(percent)
                        if percent > 0:
                            positive_changes.append(percent)
                        elif percent < 0:
                            negative_changes.append(percent)
            
            if all_changes:
                with col1:
                    st.metric("Average Change", f"{sum(all_changes)/len(all_changes):.2f}%")
                
                with col2:
                    if positive_changes:
                        st.metric("Average Gain", f"+{sum(positive_changes)/len(positive_changes):.2f}%")
                    else:
                        st.metric("Average Gain", "0.00%")
                
                with col3:
                    if negative_changes:
                        st.metric("Average Loss", f"{sum(negative_changes)/len(negative_changes):.2f}%")
                    else:
                        st.metric("Average Loss", "0.00%")
        else:
            st.error("No data could be retrieved for the selected assets.")

def main():
    """Main Streamlit app function."""
    st.set_page_config(
        page_title="Asset Performance Matrix",
        page_icon="📊",
        layout="wide"
    )
    
    # Custom CSS for better styling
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
    
    create_performance_matrix()
    
    # Footer
    st.markdown("---")
    st.markdown("**Note:** Green = >10% gain, Red = <-10% loss, Gray = -10% to +10%")
    st.markdown("*Data may be limited due to API restrictions*")

if __name__ == "__main__":
    main()