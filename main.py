"""Entry point with SSL compatibility fix for Python 3.14."""
import asyncio
import ssl
import config
import database as db
from telegram.ext import Application, CommandHandler, CallbackQueryHandler
from bot import start, help_cmd, handle_callback
from scheduler import start_scheduler
import telegram.request


async def main():
    if not config.BOT_TOKEN:
        raise ValueError("BOT_TOKEN not set. Check your .env file.")

    db.init_db()
    print("Database initialized.")

    # Create SSL context compatible with Telegram servers
    ssl_context = ssl.create_default_context()
    ssl_context.minimum_version = ssl.TLSVersion.TLSv1_2
    ssl_context.set_ciphers('DEFAULT@SECLEVEL=1')

    # Build bot with custom HTTP request handler
    request_handler = telegram.request.HTTPXRequest(
        connection_pool_size=8,
        connect_timeout=30.0,
        read_timeout=30.0,
        write_timeout=30.0,
    )

    app = Application.builder() \
        .token(config.BOT_TOKEN) \
        .request(request_handler) \
        .build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CallbackQueryHandler(handle_callback))

    start_scheduler()

    print("Bot is running. Press Ctrl+C to stop.")

    async with app:
        await app.start()
        await app.updater.start_polling(allowed_updates=['message', 'callback_query'])
        try:
            await asyncio.Event().wait()
        except (KeyboardInterrupt, SystemExit):
            pass
        finally:
            await app.updater.stop()
            await app.stop()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nBot stopped.")
