#!/usr/bin/env bash
# One-shot daily refresh script for use with cron/launchd.
#
# Recommended cron line (runs at 10:00 AM EST every day):
#   0 10 * * * /Users/gabe/Desktop/DS_Projects/Claude_Code_Stock_Analysis/scripts/run_daily_refresh.sh
#
# If your machine is not in the America/New_York timezone, schedule cron to
# fire at the equivalent local time, or use the Python scheduler instead:
#   python3 code/scheduler.py

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

mkdir -p logs

echo "[$(date '+%Y-%m-%d %H:%M:%S %Z')] Starting daily refresh..." >> logs/daily_refresh.log
python3 code/data_prefetcher.py >> logs/daily_refresh.log 2>&1
echo "[$(date '+%Y-%m-%d %H:%M:%S %Z')] Daily refresh complete." >> logs/daily_refresh.log
