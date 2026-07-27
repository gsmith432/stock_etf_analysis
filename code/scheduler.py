#!/usr/bin/env python3
"""
Daily scheduler for the Asset Performance Matrix.

Runs the data pre-fetcher once at startup and then every day at 10:00 AM EST.
Keep this script running in the background (e.g., with tmux, screen, or as a
service). It uses Python 3.9+ zoneinfo for timezone-aware scheduling.
"""

import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from data_prefetcher import main as prefetch_main

EST = ZoneInfo("America/New_York")


def refresh_job():
    """Run the data pre-fetcher and log start/end times."""
    print(f"\n⏰ Scheduled refresh started at {datetime.now(EST).isoformat()}")
    prefetch_main()
    print(f"✅ Refresh job complete at {datetime.now(EST).isoformat()}")


def _seconds_until_10am_est() -> float:
    """Return the number of seconds until the next 10:00 AM EST."""
    now_est = datetime.now(EST)
    target = now_est.replace(hour=10, minute=0, second=0, microsecond=0)
    if now_est >= target:
        target += timedelta(days=1)
    return (target - now_est).total_seconds()


def main():
    print("🕙 Daily refresh scheduler started.")
    print("   Will run every day at 10:00 AM EST.")
    print("   Press Ctrl+C to stop.\n")

    # Run once immediately so the cache is populated on first start.
    refresh_job()

    # Always sleep until the next clock-aligned 10:00 AM EST. Anchoring to
    # wall-clock time (not "24 hours after the previous job finished") keeps
    # long prefetch runs from drifting the daily schedule later each day.
    while True:
        wait = _seconds_until_10am_est()
        print(f"Sleeping {wait / 3600:.1f} hours until 10:00 AM EST...\n")
        time.sleep(wait)
        refresh_job()


if __name__ == "__main__":
    main()
