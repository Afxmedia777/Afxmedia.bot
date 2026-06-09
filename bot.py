from telegram import *
from telegram.ext import *
import sqlite3

TOKEN = "8273323556:AAF0wazGq2ppd_XPX06o6xdYzZBOZUBBd5s"
ADMIN_ID = 123456789
CHANNELS = ["@Afx_media"]

conn = sqlite3.connect("kino.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY)")
cursor.execute("CREATE TABLE IF NOT EXISTS movies (code TEXT, link TEXT)")
conn.commit()

def add_user(user_id):
    cursor.execute("INSERT OR IGNORE INTO users VALUES (?)", (user_id,))
    conn.commit()

async def check_sub(user_id, bot):
    for ch in CHANNELS:
        member = await bot.get_chat_member(ch, user_id)
        if member.status not in ["member", "administrator", "creator"]:
            return False
    return True

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    add_user(user_id)

    if not await check_sub(user_id, context.bot):
        buttons = [
            [InlineKeyboardButton("📢 Kanalga obuna bo‘lish", url="https://t.me/Afx_media")],
            [InlineKeyboardButton("✅ Tekshirish", callback_data="check")]
        ]

        await update.message.reply_text(
            "Assalomu alaykum 👋\nObuna bo‘ling",
            reply_markup=InlineKeyboardMarkup(buttons)
        )
    else:
        await update.message.reply_text("🎬 Kino kod yuboring")

async def check_btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id

    if await check_sub(user_id, context.bot):
        await query.message.edit_text("✅ Endi kino yozing")
    else:
        await query.answer("❌ Obuna bo‘lmadingiz", show_alert=True)

async def kino(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text

    cursor.execute("SELECT link FROM movies WHERE code=?", (code,))
    result = cursor.fetchone()

    if result:
        await update.message.reply_text(f"🎬 {result[0]}")
    else:
        await update.message.reply_text("❌ Topilmadi")

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(check_btn))
app.add_handler(MessageHandler(filters.TEXT, kino))

app.run_polling()
