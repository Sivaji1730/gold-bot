"""Buy Score calculation and simple forecasting."""
from datetime import datetime, timedelta
import statistics
import database as db


def calculate_buy_score(prices_rows) -> dict:
    """Buy Score 0-100. Higher = better buying opportunity."""
    if len(prices_rows) < 7:
        return {'score': 50, 'reason': 'Insufficient data (need 7+ days)'}

    prices = [r['price_24k_per_gram'] for r in prices_rows if r['price_24k_per_gram']]
    if not prices:
        return {'score': 50, 'reason': 'No price data'}

    current = prices[-1]
    last_30 = prices[-30:] if len(prices) >= 30 else prices
    avg_30 = statistics.mean(last_30)
    low_30 = min(last_30)
    high_30 = max(last_30)

    # Factor 1: Below 30-day average (40 pts)
    pct_vs_avg = ((current - avg_30) / avg_30) * 100
    if pct_vs_avg < 0:
        s1 = min(40, abs(pct_vs_avg) * 20)
    else:
        s1 = max(0, 40 - pct_vs_avg * 25)

    # Factor 2: 7-day trend (30 pts)
    seven_day_ago = prices[-7] if len(prices) >= 7 else prices[0]
    trend_pct = ((current - seven_day_ago) / seven_day_ago) * 100
    if trend_pct < 0:
        s2 = min(30, abs(trend_pct) * 8)
    else:
        s2 = max(0, 30 - trend_pct * 10)

    # Factor 3: Position in 30-day range (30 pts)
    if high_30 > low_30:
        position = (current - low_30) / (high_30 - low_30)
        s3 = (1 - position) * 30
    else:
        s3 = 15

    score = int(round(max(0, min(100, s1 + s2 + s3))))

    if score >= 80:
        reason = f"Excellent: ₹{current:,.0f} is {abs(pct_vs_avg):.1f}% below 30-day avg"
    elif score >= 65:
        reason = f"Good: Below recent average, near 30-day low"
    elif score >= 45:
        reason = f"Average: Price near 30-day mean (₹{avg_30:,.0f})"
    else:
        reason = f"Wait: ₹{current:,.0f} is {pct_vs_avg:.1f}% above 30-day avg"

    return {
        'score': score,
        'reason': reason,
        'current': current,
        'avg_30': round(avg_30, 2),
        'low_30': low_30,
        'high_30': high_30,
    }


def predict_tomorrow(prices_rows) -> dict:
    """Returns a RANGE, not a point estimate."""
    if len(prices_rows) < 7:
        return {'success': False, 'error': 'Need at least 7 days of data'}

    prices = [r['price_24k_per_gram'] for r in prices_rows if r['price_24k_per_gram']]
    last_7 = prices[-7:]
    predicted = statistics.mean(last_7)
    std_dev = statistics.stdev(last_7) if len(last_7) > 1 else 0

    return {
        'success': True,
        'predicted': round(predicted, 2),
        'low': round(predicted - std_dev, 2),
        'high': round(predicted + std_dev, 2),
        'confidence': round(max(50, min(95, 100 - (std_dev / predicted * 1500))), 1),
    }


def score_label(score: int) -> tuple:
    if score >= 80:
        return 'Excellent Opportunity', '🟢'
    elif score >= 65:
        return 'Good Time', '🟢'
    elif score >= 45:
        return 'Average', '🟡'
    elif score >= 30:
        return 'Wait', '🟠'
    else:
        return 'Avoid', '🔴'


def get_trend(prices_rows, days: int) -> dict:
    if len(prices_rows) < 2:
        return {'change_pct': 0, 'change_abs': 0}

    current = prices_rows[-1]['price_24k_per_gram']
    cutoff = datetime.now() - timedelta(days=days)

    old_price = None
    for row in prices_rows:
        if datetime.fromisoformat(row['timestamp']) >= cutoff:
            old_price = row['price_24k_per_gram']
            break

    if not old_price or old_price == 0:
        return {'change_pct': 0, 'change_abs': 0}

    change_abs = current - old_price
    change_pct = (change_abs / old_price) * 100
    return {
        'change_pct': round(change_pct, 2),
        'change_abs': round(change_abs, 2),
        'old_price': old_price,
        'current': current,
    }
