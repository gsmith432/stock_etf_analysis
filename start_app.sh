#!/bin/bash

# Asset Performance Matrix - Startup Script
# This script installs dependencies, fetches asset data, and starts the Streamlit app.

# Exit immediately if any command fails
set -e

# Change to the directory where this script is located
cd "$(dirname "$0")"

echo "=============================================="
echo "Asset Performance Matrix - Startup"
echo "=============================================="

# Install dependencies
echo ""
echo "Step 1: Installing dependencies..."
pip install -r requirements.txt

# Pre-fetch asset data
echo ""
echo "Step 2: Fetching asset data..."
python code/data_prefetcher.py

# Launch the Streamlit app
echo ""
echo "Step 3: Starting Streamlit app..."
echo "Open your browser at http://localhost:8501"
echo ""
streamlit run app/streamlit_app.py
