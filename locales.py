"""Multi-language strings."""

T = {
    'en': {
        'welcome': "👋 *Welcome to Gold Smart Assistant!*\n\n"
                   "I help you buy gold at better prices.\n\n"
                   "_This is information only, not financial advice._",
        'choose_lang': "Choose your language:",
        'choose_gold': "Which gold do you want to track?",
        'menu': "Main Menu:",
        'today_title': "📊 *Today's Gold Price*",
        'price_24k': "24K (per gram)",
        'price_22k': "22K (per gram)",
        'updated': "Last updated",
        'disclaimer': "⚠️ Prices are indicative. Jewellery includes making charges (8-25%).",
        'no_data': "No price data yet. Please try again in a few minutes.",
        'forecast_title': "🔮 *Tomorrow's Forecast*",
        'predicted_range': "Expected range",
        'confidence': "Confidence",
        'based_on': "Based on last 7 days",
        'buy_score_title': "🤖 *Buy Opportunity Score*",
        'trend_title': "📈 *Price Trend*",
        'choose_trend': "Choose period:",
        'insufficient_data': "Not enough data yet. Need at least 7 days of history.",
        'settings_title': "⚙ *Settings*",
    },
    'ta': {
        'welcome': "👋 *வணக்கம்!*\n\n"
                   "சிறந்த விலையில் தங்கம் வாங்க உதவுகிறேன்.\n\n"
                   "_இது தகவல் மட்டுமே, நிதி ஆலோசனை அல்ல._",
        'choose_lang': "மொழியைத் தேர்ந்தெடுக்கவும்:",
        'choose_gold': "எந்தத் தங்கத்தைப் பின்தொடர விரும்புகிறீர்கள்?",
        'menu': "முதன்மை மெனு:",
        'today_title': "📊 *இன்றைய தங்க விலை*",
        'price_24k': "24K (கிராம் ஒன்றுக்கு)",
        'price_22k': "22K (கிராம் ஒன்றுக்கு)",
        'updated': "கடைசியாக புதுப்பிக்கப்பட்டது",
        'disclaimer': "⚠️ விலைகள் குறிப்பானவை. நகைகளில் உருவாக்கக் கட்டணம் (8-25%) உண்டு.",
        'no_data': "விலை தரவு இல்லை. சில நிமிடங்களில் மீண்டும் முயற்சிக்கவும்.",
        'forecast_title': "🔮 *நாளைய முன்னறிவிப்பு*",
        'predicted_range': "எதிர்பார்க்கப்படும் வரம்பு",
        'confidence': "நம்பகத்தன்மை",
        'based_on': "கடந்த 7 நாட்களின் அடிப்படையில்",
        'buy_score_title': "🤖 *வாங்கும் வாய்ப்பு மதிப்பெண்*",
        'trend_title': "📈 *விலை போக்கு*",
        'choose_trend': "காலத்தைத் தேர்ந்தெடுக்கவும்:",
        'insufficient_data': "போதுமான தரவு இல்லை. குறைந்தது 7 நாட்கள் வரலாறு தேவை.",
        'settings_title': "⚙ *அமைப்புகள்*",
    },
}


def t(key: str, lang: str = 'en') -> str:
    return T.get(lang, T['en']).get(key, T['en'].get(key, key))
