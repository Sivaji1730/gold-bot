"""Background jobs: fetch prices for multiple cities every 10 minutes."""
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import database as db
import price_service
import analysis


async def collect_all_city_prices():
    """Fetch and store prices for all configured cities."""
    print(f"[{datetime.now()}] Collecting prices for all cities...")
    results = await price_service.price_service.get_all_city_prices()

    if not results:
        print("  x No prices collected (all failed)")
        return

    for price_data in results:
        db.save_price(price_data)
        city = price_data.get('city', 'Unknown')
        change_24k = price_data.get('change_pct_24k', 0)
        print(f"  + {city}: 24K Rs.{price_data['price_24k']} ({change_24k:+.0f}) | 22K Rs.{price_data['price_22k']}")

    # Calculate buy score using Chennai prices
    prices = db.get_recent_prices(days=30)
    if len(prices) >= 7:
        score_data = analysis.calculate_buy_score(prices)
        with db.get_db() as conn:
            c = conn.cursor()
            c.execute('''INSERT INTO buy_scores (timestamp, score, price_24k, reason)
                        VALUES (?, ?, ?, ?)''',
                      (datetime.now().isoformat(), score_data['score'],
                       score_data['current'], score_data['reason']))


def start_scheduler():
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        collect_all_city_prices,
        'interval',
        minutes=10,
        id='price_collection',
        next_run_time=datetime.now(),
    )
    scheduler.start()
    print("Scheduler started: collecting prices every 10 minutes")
    return scheduler
