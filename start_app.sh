#!/bin/bash

# Asset Performance Matrix - Startup Script
# Installs dependencies, fetches asset data once daily at 10 AM EST, and starts the Streamlit app.

set -euo pipefail

cd "$(dirname "$0")"

echo "=============================================="
echo "Asset Performance Matrix - Startup"
echo "=============================================="

echo ""
echo "Step 1: Installing dependencies..."
python3 -m pip install -q -r requirements.txt

echo ""
echo "Step 2: Checking if asset data needs refresh..."

# Determine whether data should be fetched now. Data is fetched at most once
# per day, at or after 10:00 AM America/New_York (EST/EDT) time.
should_fetch=$(python3 - <<'PY'
import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

EST = ZoneInfo("America/New_York")
CACHE_FILE = "data_files/asset_data_cache.json"
now = datetime.now(EST)
today_10am = now.replace(hour=10, minute=0, second=0, microsecond=0)

if not os.path.exists(CACHE_FILE):
    print("true")
    raise SystemExit

try:
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    last_fetch = datetime.fromisoformat(data["fetch_timestamp"])
    # Legacy caches used naive datetime.now() (host local). New writes are
    # America/New_York-aware. Attach system local for naive values so the
    # 10 AM EST cutoff is compared correctly on non-Eastern hosts.
    if last_fetch.tzinfo is None:
        local_tz = datetime.now().astimezone().tzinfo
        last_fetch = last_fetch.replace(tzinfo=local_tz)
    last_fetch = last_fetch.astimezone(EST)
except Exception:
    print("true")
    raise SystemExit

if now < today_10am:
    # Before 10 AM EST: keep today's data if we already have it, otherwise fetch.
    print("false" if last_fetch.date() == now.date() else "true")
else:
    # At or after 10 AM EST: fetch only if the last fetch happened before today 10 AM.
    print("false" if last_fetch >= today_10am else "true")
PY
)

if [ "$should_fetch" = "true" ]; then
    echo "Fetching asset data (Yahoo Finance + CoinGecko)..."
    python3 code/data_prefetcher.py
else
    echo "Asset data already up to date for today. Skipping fetch."
fi

echo ""
echo "Step 3: Starting Streamlit app..."
echo "Open your browser at http://localhost:8501"
echo ""
python3 -m streamlit run app/streamlit_app.py
