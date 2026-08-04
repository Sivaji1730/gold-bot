"""Configuration loaded from environment variables."""
import os
from dotenv import load_dotenv

load_dotenv()

# Required
BOT_TOKEN = os.getenv("BOT_TOKEN")
GOLD_API_KEY = os.getenv("GOLD_API_KEY")

# Optional with defaults
DB_PATH = os.getenv("DB_PATH", "gold_bot.db")
PRICE_UPDATE_INTERVAL_MINUTES = int(os.getenv("PRICE_UPDATE_INTERVAL_MINUTES", "10"))
ADMIN_USER_IDS = [int(x) for x in os.getenv("ADMIN_USER_IDS", "").split(",") if x]

# Indian market realities
IMPORT_DUTY_PCT = 6.0
GST_PCT = 3.0
TYPICAL_MAKING_CHARGES_PCT = 12.0

# Buy Score thresholds
BUY_SCORE_EXCELLENT = 80
BUY_SCORE_GOOD = 65
BUY_SCORE_AVERAGE = 45
