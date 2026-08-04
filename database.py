"""All SQLite operations in one place."""
import sqlite3
from datetime import datetime
from contextlib import contextmanager
import config


@contextmanager
def get_db():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Create all tables. Safe to call multiple times."""
    with get_db() as conn:
        c = conn.cursor()

        c.execute('''CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            language TEXT DEFAULT 'en',
            gold_type TEXT DEFAULT 'both',
            notifications INTEGER DEFAULT 1,
            alert_frequency TEXT DEFAULT 'important',
            joined_date TEXT,
            last_active TEXT
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            city TEXT DEFAULT 'chennai',
            price_24k_per_gram REAL,
            price_22k_per_gram REAL,
            price_international_per_oz REAL,
            usd_inr REAL,
            source TEXT,
            change_pct REAL,
            change_24k REAL DEFAULT 0,
            change_22k REAL DEFAULT 0
        )''')
        c.execute('CREATE INDEX IF NOT EXISTS idx_ph_ts ON price_history(timestamp)')

        c.execute('''CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            made_at TEXT NOT NULL,
            target_date TEXT NOT NULL,
            predicted_24k REAL,
            predicted_low REAL,
            predicted_high REAL,
            confidence REAL,
            actual_24k REAL,
            accuracy_pct REAL
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            alert_type TEXT NOT NULL,
            threshold REAL,
            gold_type TEXT DEFAULT '24k',
            active INTEGER DEFAULT 1,
            created_at TEXT,
            last_triggered TEXT
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS buy_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            score INTEGER,
            price_24k REAL,
            reason TEXT
        )''')


def upsert_user(user_id, username=None, first_name=None):
    now = datetime.now().isoformat()
    with get_db() as conn:
        c = conn.cursor()
        c.execute('SELECT user_id FROM users WHERE user_id = ?', (user_id,))
        if c.fetchone():
            c.execute('UPDATE users SET last_active = ? WHERE user_id = ?', (now, user_id))
        else:
            c.execute('''INSERT INTO users
                (user_id, username, first_name, joined_date, last_active)
                VALUES (?, ?, ?, ?, ?)''',
                (user_id, username, first_name, now, now))


def get_user(user_id):
    with get_db() as conn:
        c = conn.cursor()
        c.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        return c.fetchone()


def update_user_setting(user_id, field, value):
    allowed = ['language', 'gold_type', 'notifications', 'alert_frequency']
    if field not in allowed:
        raise ValueError(f"Field {field} not allowed")
    with get_db() as conn:
        c = conn.cursor()
        c.execute(f'UPDATE users SET {field} = ? WHERE user_id = ?', (value, user_id))


def save_price(price_data):
    with get_db() as conn:
        c = conn.cursor()
        c.execute('''INSERT INTO price_history
            (timestamp, city, price_24k_per_gram, price_22k_per_gram,
             price_international_per_oz, usd_inr, source, change_pct,
             change_24k, change_22k)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (price_data['timestamp'],
             price_data.get('city', 'Chennai'),
             price_data['price_24k'], price_data['price_22k'],
             price_data.get('international'), price_data.get('usd_inr'),
             price_data.get('source'),
             price_data.get('change_pct', price_data.get('change_pct_24k', 0)),
             price_data.get('change_pct_24k', 0),
             price_data.get('change_pct_22k', 0)))


def get_recent_prices(days=30):
    """Returns list of sqlite3.Row."""
    with get_db() as conn:
        c = conn.cursor()
        c.execute('''SELECT * FROM price_history
                    WHERE timestamp > datetime('now', ?)
                    ORDER BY timestamp ASC''',
                  (f'-{days} days',))
        return c.fetchall()


def get_users_with_notifications():
    with get_db() as conn:
        c = conn.cursor()
        c.execute('SELECT * FROM users WHERE notifications = 1')
        return c.fetchall()
