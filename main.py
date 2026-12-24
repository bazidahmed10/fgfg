import logging
import os
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, MessageHandler,
    ContextTypes, filters
)
from telegram import Update

from bot.config import BOT_TOKEN, CHANNEL_ID, CHANNEL_LINK, ADMIN_IDS
from bot.database import init_db
from bot.handlers import (
    start, button_handler, admin_command, addmaterial_command,
    addnote_command, broadcast_command, cancel_command,
    admin_document_handler, admin_text_handler, ordinary_text_handler,
    unknown_command
)

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing.")
    if not ADMIN_IDS:
        logger.warning("ADMIN_IDS is empty. Admin features will be unavailable.")

    init_db()
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin_command))
    app.add_handler(CommandHandler("addmaterial", addmaterial_command))
    app.add_handler(CommandHandler("addnote", addnote_command))
    app.add_handler(CommandHandler("broadcast", broadcast_command))
    app.add_handler(CommandHandler("cancel", cancel_command))

    app.add_handler(CallbackQueryHandler(button_handler))

    # Admin upload flows are checked before general text handling.
    app.add_handler(MessageHandler(filters.Document.ALL, admin_document_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, admin_text_handler))
    app.add_handler(MessageHandler(filters.TEXT, ordinary_text_handler))
    app.add_handler(MessageHandler(filters.COMMAND, unknown_command))

    logger.info("Teacheropedia bot is starting.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
