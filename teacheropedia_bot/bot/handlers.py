import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ChatMemberStatus
from telegram.error import TelegramError
from telegram.ext import ContextTypes

from bot.config import CHANNEL_ID, CHANNEL_LINK, ADMIN_IDS
from bot.database import (
    save_user, add_material, list_materials, get_material,
    count_users, count_materials, all_user_ids
)
from bot.keyboards import join_keyboard, main_menu, admin_menu, material_list

logger = logging.getLogger(__name__)
JOIN_TEXT = (
    "👋 Welcome to Teacheropedia Official!\n\n"
    "To access notes and study materials, please join our Telegram channel first.\n"
    "After joining, tap **Verify Membership**."
)

def is_admin(user_id):
    return user_id in ADMIN_IDS

async def is_member(user_id, context):
    try:
        member = await context.bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in (
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.OWNER,
        ) or (member.status == ChatMemberStatus.RESTRICTED and member.is_member)
    except TelegramError as exc:
        logger.warning("Membership check failed for %s: %s", user_id, exc)
        return False

async def show_join(update, context):
    text = JOIN_TEXT
    if update.callback_query:
        await update.callback_query.edit_message_text(
            text, reply_markup=join_keyboard(), parse_mode="Markdown"
        )
    else:
        await update.effective_message.reply_text(
            text, reply_markup=join_keyboard(), parse_mode="Markdown"
        )

async def show_home(update, context):
    text = (
        "🎓 **Teacheropedia Official**\n\n"
        "Welcome! Choose an option below to explore educational resources."
    )
    if update.callback_query:
        await update.callback_query.edit_message_text(
            text, reply_markup=main_menu(), parse_mode="Markdown"
        )
    else:
        await update.effective_message.reply_text(
            text, reply_markup=main_menu(), parse_mode="Markdown"
        )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    save_user(user)
    if await is_member(user.id, context):
        await show_home(update, context)
    else:
        await show_join(update, context)

async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ You are not authorized to use the admin panel.")
        return
    context.user_data.pop("admin_action", None)
    await update.message.reply_text("🛠 **Admin Panel**", reply_markup=admin_menu(), parse_mode="Markdown")

async def addmaterial_command(update, context):
    if not is_admin(update.effective_user.id):
        return await update.message.reply_text("⛔ Admin only.")
    context.user_data["admin_action"] = "await_document"
    await update.message.reply_text(
        "Send the PDF/document now. Add an optional caption as its title.\n"
        "Use /cancel to stop."
    )

async def addnote_command(update, context):
    if not is_admin(update.effective_user.id):
        return await update.message.reply_text("⛔ Admin only.")
    context.user_data["admin_action"] = "await_note"
    await update.message.reply_text(
        "Send the note text now. The first line will be used as its title.\n"
        "Use /cancel to stop."
    )

async def broadcast_command(update, context):
    if not is_admin(update.effective_user.id):
        return await update.message.reply_text("⛔ Admin only.")
    context.user_data["admin_action"] = "await_broadcast"
    await update.message.reply_text(
        "Send the text you want to broadcast to bot users.\n"
        "Use /cancel to stop."
    )

async def cancel_command(update, context):
    context.user_data.pop("admin_action", None)
    await update.message.reply_text("Cancelled.")

async def admin_document_handler(update, context):
    action = context.user_data.get("admin_action")
    if action != "await_document":
        return
    if not is_admin(update.effective_user.id):
        context.user_data.pop("admin_action", None)
        return
    doc = update.message.document
    title = update.message.caption or doc.file_name or "Untitled document"
    add_material(
        "pdf", title, file_id=doc.file_id, file_name=doc.file_name,
        added_by=update.effective_user.id
    )
    context.user_data.pop("admin_action", None)
    await update.message.reply_text(f"✅ Added to PDFs: {title}")

async def admin_text_handler(update, context):
    action = context.user_data.get("admin_action")
    if not action:
        if not await is_member(update.effective_user.id, context):
            await show_join(update, context)
        else:
            await update.message.reply_text(
                "Please choose an option from the menu. Send /start to open it."
            )
        return
    if not is_admin(update.effective_user.id):
        context.user_data.pop("admin_action", None)
        return

    text = update.message.text.strip()
    if action == "await_note":
        lines = text.splitlines()
        title = lines[0][:100] if lines else "Study note"
        add_material("notes", title, body=text, added_by=update.effective_user.id)
        context.user_data.pop("admin_action", None)
        await update.message.reply_text(f"✅ Note added: {title}")
    elif action == "await_broadcast":
        context.user_data.pop("admin_action", None)
        sent, failed = 0, 0
        await update.message.reply_text("📣 Starting broadcast…")
        for user_id in all_user_ids():
            try:
                await context.bot.send_message(chat_id=user_id, text=text)
                sent += 1
            except TelegramError:
                failed += 1
        await update.message.reply_text(
            f"Broadcast finished.\n✅ Sent: {sent}\n⚠️ Failed: {failed}"
        )

async def ordinary_text_handler(update, context):
    if context.user_data.get("admin_action"):
        return
    if not await is_member(update.effective_user.id, context):
        await show_join(update, context)
        return
    await update.message.reply_text("Please choose an option from the menu. Send /start to open it.")

async def unknown_command(update, context):
    if not await is_member(update.effective_user.id, context):
        await show_join(update, context)
    else:
        await update.message.reply_text("Unknown command. Send /start to open the menu.")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data

    # Membership is rechecked for every user-facing feature.
    if data == "verify":
        if await is_member(user_id, context):
            await query.edit_message_text(
                "✅ Membership verified! Welcome to Teacheropedia.",
                reply_markup=main_menu()
            )
        else:
            await query.edit_message_text(
                "❌ Membership not detected yet. Join the channel, then tap Verify again.",
                reply_markup=join_keyboard()
            )
        return

    if data.startswith("admin:"):
        if not is_admin(user_id):
            await query.answer("Admin only.", show_alert=True)
            return
        action = data.split(":", 1)[1]
        if action == "stats":
            await query.edit_message_text(
                f"📊 **Bot Statistics**\n\nUsers: {count_users()}\nMaterials: {count_materials()}",
                reply_markup=admin_menu(), parse_mode="Markdown"
            )
        elif action == "addmaterial":
            context.user_data["admin_action"] = "await_document"
            await query.edit_message_text("Send the PDF/document as your next message. Optional caption becomes its title. Use /cancel to stop.")
        elif action == "addnote":
            context.user_data["admin_action"] = "await_note"
            await query.edit_message_text("Send the note text as your next message. First line becomes its title. Use /cancel to stop.")
        elif action == "broadcast":
            context.user_data["admin_action"] = "await_broadcast"
            await query.edit_message_text("Send the broadcast text as your next message. Use /cancel to stop.")
        return

    if data == "home":
        if not await is_member(user_id, context):
            return await show_join(update, context)
        return await show_home(update, context)

    if data == "about":
        if not await is_member(user_id, context):
            return await show_join(update, context)
        return await query.edit_message_text(
            "ℹ️ **About Teacheropedia Official**\n\n"
            "Teacheropedia shares educational notes, PDFs and study resources.\n"
            "Join our channel for updates.",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📢 Open Channel", url=CHANNEL_LINK)],
                [InlineKeyboardButton("🏠 Main menu", callback_data="home")]
            ]),
            parse_mode="Markdown"
        )

    if data == "materials":
        if not await is_member(user_id, context):
            return await show_join(update, context)
        return await query.edit_message_text(
            "📚 **Study Materials**\n\nChoose a category:",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📝 Notes", callback_data="list:notes:0")],
                [InlineKeyboardButton("📄 PDFs", callback_data="list:pdf:0")],
                [InlineKeyboardButton("🏠 Main menu", callback_data="home")]
            ]),
            parse_mode="Markdown"
        )

    if data.startswith("list:"):
        if not await is_member(user_id, context):
            return await show_join(update, context)
        _, kind, offset_text = data.split(":")
        offset = int(offset_text)
        items = list_materials(kind, limit=8, offset=offset)
        title = "Notes" if kind == "notes" else "PDFs"
        if not items:
            return await query.edit_message_text(
                f"No {title.lower()} have been added yet.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ Back", callback_data="materials")]
                ])
            )
        return await query.edit_message_text(
            f"📚 **{title}** — choose an item:",
            reply_markup=material_list(items, kind, offset),
            parse_mode="Markdown"
        )

    if data.startswith("material:"):
        if not await is_member(user_id, context):
            return await show_join(update, context)
        material_id = int(data.split(":")[1])
        item = get_material(material_id)
        if not item:
            return await query.edit_message_text("This item is no longer available.")
        if item["kind"] == "notes":
            body = item["body"] or ""
            await query.edit_message_text(
                f"📝 **{item['title']}**\n\n{body}",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ Back to Notes", callback_data="list:notes:0")],
                    [InlineKeyboardButton("🏠 Main menu", callback_data="home")]
                ]),
            )
        else:
            await context.bot.send_document(
                chat_id=user_id,
                document=item["file_id"],
                caption=f"📄 {item['title']}"
            )
            await query.edit_message_text(
                "✅ Your PDF/document has been sent.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ Back to PDFs", callback_data="list:pdf:0")],
                    [InlineKeyboardButton("🏠 Main menu", callback_data="home")]
                ])
            )
