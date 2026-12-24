from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from bot.config import CHANNEL_LINK

def join_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 Join Teacheropedia Official", url=CHANNEL_LINK)],
        [InlineKeyboardButton("✅ I have joined — Verify", callback_data="verify")]
    ])

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📚 Study Materials", callback_data="materials")],
        [
            InlineKeyboardButton("📝 Notes", callback_data="list:notes:0"),
            InlineKeyboardButton("📄 PDFs", callback_data="list:pdf:0")
        ],
        [InlineKeyboardButton("ℹ️ About", callback_data="about")],
        [InlineKeyboardButton("📢 Join Channel", url=CHANNEL_LINK)]
    ])

def admin_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📤 Add PDF / Document", callback_data="admin:addmaterial")],
        [InlineKeyboardButton("📝 Add Note", callback_data="admin:addnote")],
        [InlineKeyboardButton("📣 Broadcast", callback_data="admin:broadcast")],
        [InlineKeyboardButton("📊 Statistics", callback_data="admin:stats")],
        [InlineKeyboardButton("🏠 Main menu", callback_data="home")]
    ])

def material_list(items, kind, offset):
    rows = []
    for item in items:
        icon = "📄" if kind == "pdf" else "📝"
        rows.append([InlineKeyboardButton(
            f"{icon} {item['title'][:48]}",
            callback_data=f"material:{item['id']}"
        )])
    nav = []
    if offset > 0:
        nav.append(InlineKeyboardButton("⬅️ Previous", callback_data=f"list:{kind}:{max(0, offset-8)}"))
    if len(items) == 8:
        nav.append(InlineKeyboardButton("Next ➡️", callback_data=f"list:{kind}:{offset+8}"))
    if nav:
        rows.append(nav)
    rows.append([InlineKeyboardButton("🏠 Main menu", callback_data="home")])
    return InlineKeyboardMarkup(rows)
