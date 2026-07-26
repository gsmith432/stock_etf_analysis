"""
Buy signal heuristics derived from cached period performance data.

Signals are momentum screens, not fundamental analysis or investment advice.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

BUY_RULES_VERSION = 1

SHORT_PERIODS = ['7_day', '14_day', '1_month']
LONG_PERIODS = ['3_month', '6_month', '1_year']
ALL_PERIODS = SHORT_PERIODS + LONG_PERIODS


def _get_percent_change(asset_data: Dict[str, Any], period: str) -> Optional[float]:
    """Return percent change for a period, or None if unavailable."""
    analysis = asset_data.get('analysis') or {}
    period_data = analysis.get('periods', {}).get(period, {})
    if 'error' in period_data:
        return None
    value = period_data.get('percent_change')
    if value is None:
        return None
    return float(value)


def _period_averages(values: List[Optional[float]]) -> Optional[float]:
    """Average only the available period values."""
    usable = [v for v in values if v is not None]
    if not usable:
        return None
    return sum(usable) / len(usable)


def _build_entry(
    asset_name: str,
    asset_data: Dict[str, Any],
    signal: str,
    short_avg: float,
    long_avg: float,
    score: float,
) -> Dict[str, Any]:
    return {
        'asset': asset_name,
        'ticker': asset_data.get('ticker', ''),
        'category': asset_data.get('category', 'Unknown'),
        'signal': signal,
        'short_avg': round(short_avg, 2),
        'long_avg': round(long_avg, 2),
        'score': round(score, 2),
    }


def compute_buy_signals(assets: Dict[str, Any]) -> Dict[str, Any]:
    """
    Classify assets into momentum, pullback, and avoid buckets.

    Momentum: all tracked periods positive.
    Pullback: long-term uptrend with short-term weakness.
    Avoid: all long-term periods negative.
    """
    momentum: List[Dict[str, Any]] = []
    pullback: List[Dict[str, Any]] = []
    avoid: List[Dict[str, Any]] = []

    for asset_name, asset_data in assets.items():
        if asset_data.get('fetch_status') != 'success':
            continue

        short_values = [_get_percent_change(asset_data, period) for period in SHORT_PERIODS]
        long_values = [_get_percent_change(asset_data, period) for period in LONG_PERIODS]
        all_values = short_values + long_values

        if any(v is None for v in long_values):
            continue

        short_avg = _period_averages(short_values)
        long_avg = _period_averages(long_values)
        if short_avg is None or long_avg is None:
            continue

        if all(value > 0 for value in long_values) and any(
            value is not None and value <= 0 for value in short_values
        ):
            weakest_short = min(v for v in short_values if v is not None)
            pullback.append(_build_entry(
                asset_name,
                asset_data,
                'pullback',
                short_avg,
                long_avg,
                long_avg - abs(weakest_short),
            ))
        elif all(value is not None and value > 0 for value in all_values):
            momentum.append(_build_entry(
                asset_name,
                asset_data,
                'momentum',
                short_avg,
                long_avg,
                sum(all_values) / len(all_values),
            ))
        elif all(value < 0 for value in long_values):
            avoid.append(_build_entry(
                asset_name,
                asset_data,
                'avoid',
                short_avg,
                long_avg,
                long_avg,
            ))

    momentum.sort(key=lambda item: item['score'], reverse=True)
    pullback.sort(key=lambda item: item['score'], reverse=True)
    avoid.sort(key=lambda item: item['score'])

    return {
        'version': BUY_RULES_VERSION,
        'computed_at': datetime.now().isoformat(),
        'rules': {
            'short_periods': SHORT_PERIODS,
            'long_periods': LONG_PERIODS,
        },
        'counts': {
            'momentum': len(momentum),
            'pullback': len(pullback),
            'avoid': len(avoid),
        },
        'momentum': momentum,
        'pullback': pullback,
        'avoid': avoid,
    }


def build_signal_lookup(buy_summary: Dict[str, Any]) -> Dict[str, str]:
    """Map asset name to signal type for matrix highlighting."""
    lookup: Dict[str, str] = {}
    for signal_type in ('momentum', 'pullback', 'avoid'):
        for item in buy_summary.get(signal_type, []):
            lookup[item['asset']] = signal_type
    return lookup


def filter_buy_summary(buy_summary: Dict[str, Any], categories: List[str]) -> Dict[str, Any]:
    """Return a category-filtered view of the buy summary."""
    filtered = {
        'version': buy_summary.get('version', BUY_RULES_VERSION),
        'computed_at': buy_summary.get('computed_at'),
        'rules': buy_summary.get('rules', {}),
        'counts': {'momentum': 0, 'pullback': 0, 'avoid': 0},
    }

    for signal_type in ('momentum', 'pullback', 'avoid'):
        items = [
            item for item in buy_summary.get(signal_type, [])
            if item.get('category') in categories
        ]
        filtered[signal_type] = items
        filtered['counts'][signal_type] = len(items)

    return filtered
