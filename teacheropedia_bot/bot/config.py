import os

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
CHANNEL_ID = os.getenv("CHANNEL_ID", "@teacheropediaofficial").strip()
CHANNEL_LINK = os.getenv(
    "CHANNEL_LINK", "https://t.me/teacheropediaofficial"
).strip()

# Comma-separated Telegram numeric user IDs, e.g. "123456789,987654321"
ADMIN_IDS = {
    int(value.strip())
    for value in os.getenv("ADMIN_IDS", "").split(",")
    if value.strip().isdigit()
}

DB_PATH = os.getenv("DB_PATH", "teacheropedia.db")
