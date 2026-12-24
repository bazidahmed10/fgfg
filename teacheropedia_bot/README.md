# Teacheropedia Official Telegram Education Bot

A Python Telegram bot with mandatory channel membership, study-material pages,
PDF/document delivery, notes, and an admin panel.

## Features

- Force-join gate for `@teacheropediaofficial`
- Verify membership button
- Main menu, About page, Notes and PDFs pages
- Admin-only panel (`/admin`)
- Add a PDF/document with `/addmaterial` or Admin Panel
- Add a text note with `/addnote` or Admin Panel
- Broadcast text with `/broadcast` or Admin Panel
- Basic user and material statistics
- SQLite database

## 1. Create your bot

Use [@BotFather](https://t.me/BotFather) and create a bot. If a token was ever
shared publicly, revoke it and create a fresh token.

## 2. Add the bot to your channel

Add the bot as a channel administrator in `@teacheropediaofficial`.
It needs to be able to access channel membership information. The channel must
be accessible to the bot for `getChatMember` checks.

## 3. Get your Telegram numeric user ID

Use a trusted Telegram ID bot or another reliable method to find your numeric
Telegram user ID. Put it in `ADMIN_IDS`. For multiple admins, separate IDs with
commas, e.g. `123456789,987654321`.

## 4. Run locally

Python 3.10+ is recommended.

```bash
pip install -r requirements.txt
```

Set environment variables:

```bash
export BOT_TOKEN="YOUR_NEW_TOKEN"
export ADMIN_IDS="YOUR_NUMERIC_TELEGRAM_USER_ID"
export CHANNEL_ID="@teacheropediaofficial"
export CHANNEL_LINK="https://t.me/teacheropediaofficial"
python main.py
```

On Windows PowerShell, use `$env:BOT_TOKEN="..."` etc.

## 5. Deploy on Render

1. Push all project files to a GitHub repository.
2. In Render, choose **New + → Background Worker**.
3. Connect the repository.
4. Build command: `pip install -r requirements.txt`
5. Start command: `python main.py`
6. Add environment variables `BOT_TOKEN` and `ADMIN_IDS`.
7. Deploy.

A Background Worker is a continuously running service and may require a paid
Render plan. Check Render's current pricing before deploying.

## Admin commands

- `/admin` — open admin panel
- `/addmaterial` — next document upload is added to PDFs
- `/addnote` — next text message is saved as a note
- `/broadcast` — next text message is broadcast to known bot users
- `/cancel` — cancel an admin input action

## Notes and limitations

- Users must press `/start` once before the bot can message them.
- Broadcasts are text-only in this starter project.
- SQLite is suitable for a small bot. For production use with multiple
  instances or persistent deployment requirements, use a managed database
  and persistent storage.
- Admin IDs must be numeric Telegram user IDs, not usernames.
- The bot checks channel membership on user-facing callbacks and commands.
- Do not commit `.env`, bot tokens, or other secrets to GitHub.
