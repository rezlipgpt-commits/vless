# -*- coding: utf-8 -*-
import re

bot_path = '/opt/autovless/bot.py'
with open(bot_path, 'r', encoding='utf-8') as f:
    code = f.read()

# ۱. پاک کردن دستور گیر افتاده در انتهای فایل
code = re.sub(r'@app\.on_message\(filters\.command\(\[\'admin\', \'panel\'\]\).*?(?=\n@app|\n# ---|\Z)', '', code, flags=re.DOTALL)

# ۲. بازنویسی دستور به همراه تمام ۱۰ دکمه در بالاترین نقطه ممکن
correct_admin_cmd = r"""
@app.on_message(filters.command(['admin', 'panel']) & filters.private)
async def cmd_admin_ui(client, message):
    uid = message.from_user.id
    if uid not in ADMINS: return
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 آمار", callback_data="adm_stats"), InlineKeyboardButton("📢 همگانی", callback_data="adm_broadcast")],
        [InlineKeyboardButton("📨 پیام به کاربر", callback_data="adm_send"), InlineKeyboardButton("💾 بکاپ", callback_data="adm_backup")],
        [InlineKeyboardButton("🚫 مسدود", callback_data="adm_ban"), InlineKeyboardButton("✅ رفع مسدود", callback_data="adm_unban")],
        [InlineKeyboardButton("♻️ پاکسازی", callback_data="adm_cleanup"), InlineKeyboardButton("🌊 وضعیت استخر", callback_data="adm_pool")],
        [InlineKeyboardButton("⚡️ جستجوی آی‌پی", callback_data="adm_refresh")]
    ])
    await message.reply_text("👨‍💻 <b>پنل مدیریت پیشرفته ربات</b>\n\nلطفاً یکی از گزینه‌های زیر را انتخاب کنید:", reply_markup=kb, parse_mode=enums.ParseMode.HTML)
"""

anchor = "# ------------------------------------------------------------- navigation"
if anchor in code:
    code = code.replace(anchor, correct_admin_cmd + "\n" + anchor)
else:
    code = code.replace("@app.on_callback_query()", correct_admin_cmd + "\n@app.on_callback_query()")

with open(bot_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ داشبورد مدیریت با موفقیت به صدر اولویت‌ها منتقل شد!")
