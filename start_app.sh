#!/bin/bash

# Asset Performance Matrix - Startup Script
# Installs dependencies, fetches asset data, and starts the Streamlit app.

set -euo pipefail

cd "$(dirname "$0")"

echo "=============================================="
echo "Asset Performance Matrix - Startup"
echo "=============================================="

echo ""
echo "Step 1: Installing dependencies..."
python3 -m pip install -r requirements.txt

echo ""
echo "Step 2: Fetching asset data (Yahoo Finance + CoinGecko)..."
python3 code/data_prefetcher.py

echo ""
echo "Step 3: Starting Streamlit app..."
echo "Open your browser at http://localhost:8501"
echo ""
python3 -m streamlit run app/streamlit_app.py
