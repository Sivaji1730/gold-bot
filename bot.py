"""Telegram bot handlers and menu logic."""
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import database as db
import analysis
from locales import t


def main_menu_keyboard(lang='en'):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 Today's Price", callback_data='today')],
        [InlineKeyboardButton("📈 Price Trend", callback_data='trend')],
        [InlineKeyboardButton("🤖 Buy Recommendation", callback_data='buyscore')],
        [InlineKeyboardButton("🔮 Tomorrow's Forecast", callback_data='forecast')],
        [InlineKeyboardButton("🏙 Change City", callback_data='changecity')],
        [InlineKeyboardButton("🔔 Set Alert", callback_data='alerts')],
        [InlineKeyboardButton("⚙ Settings", callback_data='settings')],
    ])


def language_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("English", callback_data='lang_en')],
        [InlineKeyboardButton("தமிழ்", callback_data='lang_ta')],
    ])


def gold_type_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("24K (Pure)", callback_data='gold_24k')],
        [InlineKeyboardButton("22K (Jewellery)", callback_data='gold_22k')],
        [InlineKeyboardButton("Both", callback_data='gold_both')],
    ])


def trend_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("7 Days", callback_data='trend_7')],
        [InlineKeyboardButton("30 Days", callback_data='trend_30')],
        [InlineKeyboardButton("90 Days", callback_data='trend_90')],
        [InlineKeyboardButton("« Back", callback_data='back_main')],
    ])


def city_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Chennai", callback_data='city_chennai')],
        [InlineKeyboardButton("Bangalore", callback_data='city_bangalore')],
        [InlineKeyboardButton("Coimbatore", callback_data='city_coimbatore')],
        [InlineKeyboardButton("Pondicherry", callback_data='city_pondicherry')],
        [InlineKeyboardButton("« Back", callback_data='back_main')],
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.upsert_user(user.id, user.username, user.first_name)
    await update.message.reply_text(t('choose_lang'), reply_markup=language_keyboard())


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📖 *Available Commands*\n\n"
        "/start - Main menu\n"
        "/today - Current gold price\n"
        "/trend - Price trend\n"
        "/forecast - Tomorrow's prediction\n"
        "/buyscore - Buy opportunity score\n"
        "/help - This message\n\n"
        "_Informational only. Not financial advice._"
    )
    await update.message.reply_text(text, parse_mode='Markdown')


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user = db.get_user(query.from_user.id)
    lang = user['language'] if user else 'en'

    if data == 'today':
        await show_today(query, lang)
    elif data == 'trend':
        await query.edit_message_text(t('choose_trend', lang), reply_markup=trend_keyboard())
    elif data.startswith('trend_'):
        days = int(data.split('_')[1])
        await show_trend(query, days, lang)
    elif data == 'forecast':
        await show_forecast(query, lang)
    elif data == 'buyscore':
        await show_buy_score(query, lang)
    elif data == 'settings':
        await show_settings(query, lang)
    elif data == 'changecity':
        await query.edit_message_text(
            "🏙 *Select Your City:*",
            parse_mode='Markdown',
            reply_markup=city_keyboard()
        )
    elif data == 'back_main':
        await query.edit_message_text(t('menu', lang), reply_markup=main_menu_keyboard(lang))
    elif data == 'alerts':
        await query.edit_message_text(
            "🔔 *Alerts*\n\nAlert feature coming soon.\n\n_Stay tuned!_",
            parse_mode='Markdown',
            reply_markup=main_menu_keyboard(lang)
        )
    elif data.startswith('lang_'):
        new_lang = data.split('_')[1]
        db.update_user_setting(query.from_user.id, 'language', new_lang)
        await query.edit_message_text(
            t('choose_gold', new_lang),
            reply_markup=gold_type_keyboard()
        )
    elif data.startswith('gold_'):
        gold_type = data.split('_')[1]
        db.update_user_setting(query.from_user.id, 'gold_type', gold_type)
        await query.edit_message_text(
            t('welcome', 'en'),
            reply_markup=main_menu_keyboard('en')
        )
    elif data.startswith('city_'):
        city = data.split('_', 1)[1]
        await show_city_price(query, city, lang)


async def show_today(query, lang):
    prices = db.get_recent_prices(days=1)
    if not prices:
        await query.edit_message_text(t('no_data', lang), reply_markup=main_menu_keyboard(lang))
        return

    # Get latest price per city
    cities_data = {}
    for row in prices:
        city = row['city']
        if city not in cities_data:
            cities_data[city] = row

    text = f"{t('today_title', lang)}\n\n"
    for city, row in cities_data.items():
        change_24k = row.get('change_24k', 0) or 0
        emoji = '📈' if change_24k >= 0 else '📉'
        text += (
            f"*{city}:*\n"
            f"  24K: ₹{row['price_24k_per_gram']:,.2f} {emoji} ({change_24k:+.0f})\n"
            f"  22K: ₹{row['price_22k_per_gram']:,.2f}\n\n"
        )

    text += f"_{t('disclaimer', lang)}_"
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=main_menu_keyboard(lang))


async def show_city_price(query, city, lang):
    prices = db.get_recent_prices(days=1)
    city_prices = [r for r in prices if r['city'].lower() == city.lower()]

    if not city_prices:
        await query.edit_message_text(
            f"❌ No data for {city.title()}. Try again in a few minutes.",
            reply_markup=main_menu_keyboard(lang)
        )
        return

    latest = city_prices[-1]
    change_24k = latest.get('change_24k', 0) or 0
    change_22k = latest.get('change_22k', 0) or 0

    emoji_24 = '📈' if change_24k >= 0 else '📉'
    emoji_22 = '📈' if change_22k >= 0 else '📉'

    text = (
        f"📊 *{latest['city']} Gold Price*\n\n"
        f"💰 *24K:* ₹{latest['price_24k_per_gram']:,.2f} {emoji_24} ({change_24k:+.0f})\n"
        f"💰 *22K:* ₹{latest['price_22k_per_gram']:,.2f} {emoji_22} ({change_22k:+.0f})\n\n"
        f"🕐 {latest['timestamp'][:16]}\n\n"
        f"_{t('disclaimer', lang)}_"
    )
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=main_menu_keyboard(lang))


async def show_trend(query, days, lang):
    prices = db.get_recent_prices(days=days)
    if not prices or len(prices) < 2:
        await query.edit_message_text(t('insufficient_data', lang),
                                       reply_markup=main_menu_keyboard(lang))
        return

    trend = analysis.get_trend(prices, days)
    emoji = '📈' if trend['change_pct'] >= 0 else '📉'

    text = (
        f"{t('trend_title', lang)} ({days} days)\n\n"
        f"{emoji} Change: *₹{trend['change_abs']:+,.2f}* ({trend['change_pct']:+.2f}%)\n"
        f"Old: ₹{trend['old_price']:,.2f}\n"
        f"Current: ₹{trend['current']:,.2f}"
    )
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=main_menu_keyboard(lang))


async def show_forecast(query, lang):
    prices = db.get_recent_prices(days=14)
    pred = analysis.predict_tomorrow(prices)
    if not pred.get('success'):
        await query.edit_message_text(t('insufficient_data', lang),
                                       reply_markup=main_menu_keyboard(lang))
        return

    text = (
        f"{t('forecast_title', lang)}\n\n"
        f"📊 {t('predicted_range', lang)}:\n"
        f"   *₹{pred['low']:,.2f} – ₹{pred['high']:,.2f}*\n\n"
        f"🎯 {t('confidence', lang)}: *{pred['confidence']}%*\n\n"
        f"_{t('based_on', lang)}._\n\n"
        f"_⚠️ Predictions are estimates, not guarantees._"
    )
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=main_menu_keyboard(lang))


async def show_buy_score(query, lang):
    prices = db.get_recent_prices(days=30)
    result = analysis.calculate_buy_score(prices)
    label, emoji = analysis.score_label(result['score'])

    text = (
        f"{t('buy_score_title', lang)}\n\n"
        f"{emoji} *{result['score']}/100* — {label}\n\n"
        f"📝 {result['reason']}\n\n"
        f"30-day low: ₹{result['low_30']:,.0f}\n"
        f"30-day high: ₹{result['high_30']:,.0f}\n"
        f"30-day avg: ₹{result['avg_30']:,.0f}\n\n"
        f"_⚠️ Informational only. Not financial advice._"
    )
    await query.edit_message_text(text, parse_mode='Markdown', reply_markup=main_menu_keyboard(lang))


async def show_settings(query, lang):
    user = db.get_user(query.from_user.id)
    text = (
        f"{t('settings_title', lang)}\n\n"
        f"🗣 Language: `{user['language']}`\n"
        f"💰 Gold type: `{user['gold_type']}`\n"
        f"🔔 Notifications: `{'On' if user['notifications'] else 'Off'}`\n\n"
        f"_More settings coming soon._"
    )
    await query.edit_message_text(text, parse_mode='Markdown',
                                   reply_markup=main_menu_keyboard(lang))
